#include "mainwindow.h"
#include "ui_mainwindow.h"
#include <QStyleFactory>
#include <QListWidget>
#include <QDateTime>
#include <QFileDialog>
#include <QFile>
#include <QCryptographicHash>
#include <QTextStream>
#include <QMessageBox>
#include <QTextBlock>
#include <QDesktopServices>
#include <QPluginLoader>
#include <QNetworkInterface>
#include <QTextCodec>
#include <QTimer>

#include "version.h"
#include "cettoolplugins_hash.h"

#include <QDebug>

#define INIT_INTERFACE(mInterface, name)    \
    mInterface(qobject_cast<typeof(mInterface)>(loadPlugin(name)))
#define LOAD_INTERFACE(mInterface, name, isRemind)    \
{    \
    QString pluginErr;    \
    mInterface = qobject_cast<typeof(mInterface)>(loadPlugin(name, &pluginErr));    \
    if (!mInterface && isRemind) {    \
        if (pluginErr.isEmpty())    \
            QMessageBox::warning(this, tr("警告"), tr("缺少 (%1) 库\t").arg(name));    \
        else    \
            QMessageBox::critical(this, tr("安全警告"), pluginErr);    \
    }    \
}

#define RECORD_DIR "Record"

#define CETDIAGNOSTICINSTRUMENT_VERSION "Cet下线检测诊断仪 V" APP_VERSION " " TIP_VERSION

#define DATA_LOG_DOCUMENT_MAX_ROWS 10000000

#define SEND_FRAME_NUM "  发送帧数："
#define RECV_FRAME_NUM "  接收帧数："

MainWindow::MainWindow(QWidget *parent)
    : QMainWindow(parent)
    , ui(new Ui::MainWindow)
    , INIT_INTERFACE(m_cetLogManagerInterface, "CetLogManagerPlugin.dll")
{
    QTextCodec *codec = QTextCodec::codecForName("UTF-8");
    QTextCodec::setCodecForLocale(codec);

    ui->setupUi(this);
    this->setWindowFlags(windowFlags() & ~Qt::WindowMaximizeButtonHint);
    this->setWindowTitle(tr(CETDIAGNOSTICINSTRUMENT_VERSION));
    this->setFixedSize(sizeHint());
    
    m_mapDevtype["VCI_USBCAN1(I+)"] = VCI_USBCAN1;
    m_mapDevtype["VCI_USBCAN2(II+)"]= VCI_USBCAN2;
    m_mapDevtype["VCI_USBCAN2A"]    = VCI_USBCAN2A;
    m_mapDevtype["VCI_USBCAN_E_U"]  = VCI_USBCAN_E_U;
    m_mapDevtype["VCI_USBCAN_2E_U"] = VCI_USBCAN_2E_U;
    for(QMap<QString, int>::ConstIterator ite = m_mapDevtype.constBegin(); 
        ite != m_mapDevtype.constEnd(); ++ite) {
        ui->typeComboBox->addItem(ite.key());
    }

    sendFrameLabel = new QLabel(tr("%1%2").arg(SEND_FRAME_NUM).arg(0));
    recvFrameLabel = new QLabel(tr("%1%2").arg(RECV_FRAME_NUM).arg(0));
    QPushButton *clearCountButton = new QPushButton(tr("清空计数"), this);
    QStatusBar *sBar = statusBar();
    sBar->addWidget(sendFrameLabel, 1);
    sBar->addWidget(recvFrameLabel, 1);
    sBar->addWidget(clearCountButton);

    /** 获取支持的系统风格 
        string: "Windows"
        string: "WindowsXP"
        string: "WindowsVista"
        string: "Fusion" */
    QAction *action = NULL;
    QStringList styleList = QStyleFactory::keys();
    QActionGroup *styleActions = new QActionGroup(this);
    for (QString stylename : styleList) {
        action = styleActions->addAction(stylename);
        action->setCheckable(true);
        action->setChecked(true);
    }

    slotStyleActions(action);
    
    ui->styleMenu->addActions(styleActions->actions());
    ui->centralWidget->layout()->setMargin(15);
    ui->centralWidget->layout()->setSpacing(8);

    filterDlg = new FilterDialog(this);
    canThread = new MyCanThread();
    autoDiagDlg = new AutoDiagnose(canThread, this);
    
    QDir dir;
    QString opendir = tr("%1/%2").arg(QDir::currentPath(), RECORD_DIR);
    if (!dir.exists(opendir)) {
        dir.mkdir(opendir);
    }

    ui->timer0LineEdit->setEnabled(false);
    ui->timer1LineEdit->setEnabled(false);
    //ui->dataLogTextBrowser->setFocus();
    ui->dataLogTextBrowser->setReadOnly(true);
    QTextDocument *textDocument = ui->dataLogTextBrowser->document();
    textDocument->setMaximumBlockCount(DATA_LOG_DOCUMENT_MAX_ROWS); 

    connect(ui->configToolButton, &QToolButton::clicked, autoDiagDlg, &AutoDiagnose::show);

    connect(styleActions, &QActionGroup::triggered, this, &MainWindow::slotStyleActions);
    connect(clearCountButton, &QPushButton::clicked, this, &MainWindow::slotClearCountButton);

    connect(ui->autoRadioButton, &QRadioButton::clicked, this, &MainWindow::slotRadioButton);
    connect(ui->pointTriggerRadioButton, &QRadioButton::clicked, this, &MainWindow::slotRadioButton);

    connect(ui->connectButton, &QPushButton::clicked, this, &MainWindow::slotControlDevice);
    connect(ui->saveLogButton, &QPushButton::clicked, this, &MainWindow::slotSaveLog);
    connect(ui->clearButton, &QPushButton::clicked, this, &MainWindow::slotClearLog);
    connect(ui->DIAutoButton, &QPushButton::clicked, this, &MainWindow::slotControlAutoDiagnose);
    connect(ui->DIPointTriggerButton, &QPushButton::clicked, this, &MainWindow::slotControlAutoDiagnose);
    connect(ui->filterButton, &QPushButton::clicked, this, &MainWindow::slotFilterDialog);
    connect(ui->protocolSelectComboBox, SIGNAL(activated(int)), this, SLOT(slotProtocolSelect(int)));
    connect(ui->timeComboBox, SIGNAL(activated(int)), this, SLOT(slotTimeComboBox(int)));
    connect(ui->caseHexComboBox, SIGNAL(activated(int)), this, SLOT(slotCaseHexComboBox(int)));

    connect(canThread, &MyCanThread::showInfoSignal, this, &MainWindow::slotShowLog);
    connect(canThread, &MyCanThread::errorInfoSignal, this, &MainWindow::slotErrorInfo);
    connect(ui->baudrateComboBox, SIGNAL(activated(int)), this, SLOT(slotBaudrateIndex(int)));

    connect(ui->withCutlineCheckBox, &QCheckBox::stateChanged, canThread, &MyCanThread::slotWithCutline);
    connect(ui->genaratePacketCheckBox, &QCheckBox::stateChanged, canThread, &MyCanThread::slotGenaratePacket);

    canThread->slotWithCutline(ui->withCutlineCheckBox->checkState());

    slotProtocolSelect(ui->protocolSelectComboBox->currentIndex());

    initFeaturesPlugin();
}


MainWindow::~MainWindow()
{
    delete m_cetLogManagerInterface;
    delete m_cetLicenseInterface;
    delete m_cetUpdateInterface;
    delete m_cetProgressInterface;
    delete sendFrameLabel;
    delete recvFrameLabel;
    delete canThread;
    delete filterDlg;
    delete autoDiagDlg;
    delete ui;
}

static bool checkPluginIntegrity(const QString &dllPath, const QString &dllName)
{
    QFile f(dllPath);
    if (!f.open(QIODevice::ReadOnly))
        return false;
    QByteArray hash = QCryptographicHash::hash(f.readAll(), QCryptographicHash::Sha256).toHex();
    f.close();

    QString lowerName = dllName.toLower();
    if (lowerName == "cetlicenseplugin.dll")
        return (hash == HASH_CetLicensePlugin_DLL);
    if (lowerName == "cetupdateplugin.dll")
        return (hash == HASH_CetUpdatePlugin_DLL);
    if (lowerName == "cetprogressplugin.dll")
        return (hash == HASH_CetProgressPlugin_DLL);

    return true;
}

QObject *MainWindow::loadPlugin(const QString &dllName, QString *errInfo)
{
    QObject *plugin = nullptr;
    QDir pluginsDir("D:/Program Files (x86)/CetXiyuan/CetToolDLLs/plugins");

    if (!pluginsDir.exists()) {
        pluginsDir.setPath("./plugins");
    }

    foreach (const QString &fileName, pluginsDir.entryList(QDir::Files)) {
        if (0 == dllName.compare(fileName, Qt::CaseInsensitive)) {
            if (!checkPluginIntegrity(pluginsDir.absoluteFilePath(fileName), dllName)) {
                qWarning() << "[integrity]" << dllName << "哈希校验失败，拒绝加载";
                if (errInfo)
                    *errInfo = tr("插件 %1 哈希校验失败，可能已被篡改，已拒绝加载！").arg(dllName);
                break;
            }
            QPluginLoader pluginLoader(pluginsDir.absoluteFilePath(fileName));
            plugin = pluginLoader.instance();
            if (plugin) {
                plugin->setParent(this);
            }
            break;
        }
    }

    return plugin;
}

void MainWindow::initFeaturesPlugin()
{
    ui->logManagerMenu->addAction(tr("控制"), this, [=]() {
            m_cetLogManagerInterface->show();
        });

    static QTimer *activateTimer = new QTimer(this);
    static bool auto_timing_active = true;
    static int auto_timing_msec = 10 * 60 * 1000; // 10 分钟
    connect(activateTimer, &QTimer::timeout, this, [=]() {
        auto_timing_active = true;
        auto_timing_msec = auto_timing_msec * 2;
        if (auto_timing_msec > 24 * 60 * 60 * 1000)
            auto_timing_msec = 10 * 60 * 1000; // 超过 24 小时重置
        qWarning() << "[license:activate] The next activation time(s):" 
                   << auto_timing_msec / 1000;
        emit ui->licenseMenu->actions().first()->triggered(true);
    });

    LOAD_INTERFACE(m_cetLicenseInterface, "CetLicensePlugin.dll", true);
    if (m_cetLicenseInterface)
        m_cetLicenseInterface->initialize(PRODUCT_NAME);
    QAction *activeAction = ui->licenseMenu->addAction(tr("激活"), this, [=]() {
        int result = 0;
        bool activated = false;
        if (m_cetLicenseInterface) {
            result = (auto_timing_active ? m_cetLicenseInterface->activate()
                                         : m_cetLicenseInterface->activateWindow());
            if (CetLicenseInterface::ACTIVATE_CANCEL == result)
                goto timing_active;
            activated = (CetLicenseInterface::ACTIVATE_OK == result);
        }
        if (activated) {
            this->setWindowTitle(tr(CETDIAGNOSTICINSTRUMENT_VERSION));
            this->statusBar()->clearMessage();
        } else {
            QString expireInfo = tr("%1 [ 已到期 (%2) (%3) ]").arg(
                tr(CETDIAGNOSTICINSTRUMENT_VERSION), PRODUCT_NAME, 
                m_cetLicenseInterface? m_cetLicenseInterface->solidKey() : "");
            this->setWindowTitle(expireInfo);
            this->statusBar()->showMessage(tr("%1 请激活后使用！").arg(expireInfo), 60 * 1000);
        }
        this->centralWidget()->setEnabled(activated);
    
        if (!auto_timing_active && CetLicenseInterface::ACTIVATE_CANCEL != result) {
            QMessageBox::information(this, tr("通知"), (m_cetLicenseInterface? 
                m_cetLicenseInterface->resultString() : "") + "\t", QMessageBox::Ok);
        }
    timing_active:
        auto_timing_active = false;
        /* 第一次(10)分钟激活 第二次(10*2=20)分钟 依次类推 */
        activateTimer->start(auto_timing_msec);
    });
    QTimer::singleShot(30 * 1000, this, [=]() {                 /* 上电 30 秒后开始检测激活 */
        qWarning() << "[license:activate] The first activation time(s): 30, next time(s): 600";
        emit activeAction->triggered(true);
    });
    
    LOAD_INTERFACE(m_cetUpdateInterface, "CetUpdatePlugin.dll", true);
    if (m_cetUpdateInterface) {
        m_cetUpdateInterface->checkUpdate(APP_NAME, APP_VERSION, QCoreApplication::quit);
    }
    
    LOAD_INTERFACE(m_cetProgressInterface, "CetProgressPlugin.dll", false);
}

void MainWindow::slotStyleActions(QAction *action)
{
    QApplication::setStyle(QStyleFactory::create(action->text()));
}

void MainWindow::slotControlDevice()
{
    QString strtime = QDateTime::currentDateTime().toString("yyyy-MM-dd hh:mm:ss.zzz");
    
    if (tr("连接") == ui->connectButton->text()) {
        QString accessCode = ui->accessCodeLineEdit->text();
        QString maskCode = ui->maskCodeLineEdit->text();
        if (8 != accessCode.length()) {
            QMessageBox::warning(this, tr("warning"), tr("验收码数据格式不对 !"), QMessageBox::Ok);
            return ;
        }
        if (8 != maskCode.length()) {
            QMessageBox::warning(this, tr("warning"), tr("屏蔽码数据格式不对 !"), QMessageBox::Ok);
            return ;
        }
        canThread->setDeviceInfo(m_mapDevtype.value(ui->typeComboBox->currentText()),
                                ui->indexNumberComboBox->currentIndex(),
                                ui->CANIndexComboBox->currentIndex());
        if (!canThread->controlCanDevice(true)) {
            ui->connectButton->setChecked(false);
            return ;
        }
        
        bool ok = false;
        canThread->setDeviceParam(accessCode.toUInt(&ok, 16), maskCode.toUInt(&ok, 16),
                                ui->baudrateComboBox->currentIndex(),
                                ui->sendTypeComboBox->currentIndex(),
                                ui->frameFormatComboBox->currentIndex(),
                                ui->frameTypeComboBox->currentIndex());
        if (!canThread->startupCanDevice()) {
            return ;
        }
        canThread->setThrowRecvSignal(true);
        canThread->start(QThread::HighestPriority);
                                
        ui->devParamGroupBox->setEnabled(false);
        ui->initCANParamGroupBox->setEnabled(false);
        ui->connectButton->setText(tr("断开"));

        ui->dataLogTextBrowser->append(tr("%1 打开设备成功!").arg(strtime));
        ui->dataLogTextBrowser->append(tr("%1 启动设备\n").arg(strtime));
    } else {
        canThread->controlCanDevice(false);
        canThread->quit();
        
        ui->devParamGroupBox->setEnabled(true);
        ui->initCANParamGroupBox->setEnabled(true);
        ui->connectButton->setText(tr("连接"));

        ui->dataLogTextBrowser->append(tr("%1 断开设备成功!\n").arg(strtime));
    }
}

void MainWindow::slotSaveLog()
{
    QString prefix;
    switch (ui->protocolSelectComboBox->currentIndex()) {
        case DIPRO_UDS: prefix.append("UDS"); break;
        case DIPRO_CCP: prefix.append("CCP"); break;
        case DIPRO_XCP: prefix.append("XCP"); break;
        case DIPRO_UNKNOWN: default: prefix.append("UNKNOWN"); break;
    }
    QString curtime = QDateTime::currentDateTime().toString("yyyy-MM-dd hh-mm-ss");
    QString filePath = QFileDialog::getSaveFileName(this, tr("另存为"), 
        tr("./%1/%2-LOG-%3.txt").arg(RECORD_DIR, prefix, curtime), 
        "文本文件 (*.txt);;所有文件 (*.*)");
    if (!filePath.isEmpty()) {
        QFile file(filePath);
        if (!file.open(QIODevice::WriteOnly | QIODevice::Truncate)) {
            QMessageBox::critical(this, tr("error"), tr("%1 文件保存失败 !").arg(filePath), QMessageBox::Ok);
            return ;
        }

        QTextStream stream(&file);
        /* ui->dataLogTextEdit->toPlainText()直接转字符串 因文件太大 
           会造成动态内存分配失败 所以采用下列这种方式保存 */
        QTextBlock block = ui->dataLogTextBrowser->document()->begin();
        while (block.isValid()) {
            stream << block.text().toUtf8() << "\n";
            stream.flush();
            block = block.next();
        }
        file.close();
    }
}

void MainWindow::slotClearLog()
{
    ui->dataLogTextBrowser->clear();
    slotClearCountButton();
}

void MainWindow::slotClearCountButton()
{
    canThread->setFrameCount(0, 0);
    sendFrameLabel->setText(tr("%1%2").arg(SEND_FRAME_NUM).arg(0));
    recvFrameLabel->setText(tr("%1%2").arg(RECV_FRAME_NUM).arg(0));
}

void MainWindow::slotShowLog(const QString &info)
{
    uint recvFrameCount = 0;
    uint sendFrameCount = 0;
    canThread->getFrameCount(recvFrameCount, sendFrameCount);
    sendFrameLabel->setText(tr("%1%2").arg(SEND_FRAME_NUM).arg(sendFrameCount));
    recvFrameLabel->setText(tr("%1%2").arg(RECV_FRAME_NUM).arg(recvFrameCount));

    if ((recvFrameCount + sendFrameCount) >= DATA_LOG_DOCUMENT_MAX_ROWS) {
        slotClearLog();
    }

    //qDebug() << "info:" << info;
    ui->dataLogTextBrowser->insertPlainText(info);
    ui->dataLogTextBrowser->moveCursor(QTextCursor::End);
}

void MainWindow::slotRadioButton()
{
    QRadioButton *button = static_cast<QRadioButton *>(sender());
    if (!button) {
        return;
    }
    
    if (ui->autoRadioButton == button) {
        canThread->setAutoResponse(true);
    } else if (ui->pointTriggerRadioButton == button) {
        canThread->setAutoResponse(false);
    }
}

void MainWindow::slotControlAutoDiagnose()
{
    QPushButton *button = static_cast<QPushButton *>(sender());
    if (!button) {
        return;
    }
    
    if (tr("连接") == ui->connectButton->text()) {
        QMessageBox::warning(this, tr("warning"), tr("请先连接设备 !"), QMessageBox::Ok);
        return ;
    }

    uint8_t datalen = 0;
    uint32_t startcanid;
    BYTE data[16] = {0};

    int protocol = ui->protocolSelectComboBox->currentIndex();
    if (!autoDiagDlg->getStartCanid(protocol, &startcanid, data, &datalen)) {
        QMessageBox::warning(this, tr("warning"), tr("没有配置启动CANID !"));
        return ;
    }
    
    if (ui->DIAutoButton == button) {
        canThread->setAutoResponse(true);
        ui->autoRadioButton->setChecked(true);
    } else if (ui->DIPointTriggerButton == button) {
        canThread->setAutoResponse(false);
        ui->pointTriggerRadioButton->setChecked(true);
    }

    canThread->startupAutoDiagI(startcanid, data, datalen);
    canThread->start(QThread::HighestPriority);
}

void MainWindow::slotBaudrateIndex(int index)
{
    QString tim0 = "";
    QString tim1 = "";

    canThread->getTimerStr(index, tim0, tim1);
    ui->timer0LineEdit->setText(tim0);
    ui->timer1LineEdit->setText(tim1);
}

void MainWindow::slotTimeComboBox(int index)
{
    canThread->setShowTimeParam(index);
}

void MainWindow::slotCaseHexComboBox(int index)
{
    canThread->setShowHexParam(index);
}

void MainWindow::slotErrorInfo(int error, const QString &extend)
{
    QString text;
    switch (error) {
        case MyCanThread::ERROR_SEND:
            text.append(tr("发送失败 !"));
            break;
        case MyCanThread::ERROR_RECV:
            text.append(tr("接收失败 !"));
            break;
        case MyCanThread::ERROR_OPEN_DEVICE:
            text.append(tr("打开设备失败 !"));
            break;
        case MyCanThread::ERROR_CANINIT_DEVICE:
            text.append(tr("CAN初始化失败 !"));
            break;
        case MyCanThread::ERROR_STARTUP_DEVICE:
            text.append(tr("启动设备失败 !"));
            break;
        case MyCanThread::ERROR_CLOSE_DEVICE:
            text.append(tr("关闭设备失败 !"));
            break;
        default:
            text.append(tr("未知错误 !"));
            break;
    }

    text.append("\r\n" + extend);
    QMessageBox::critical(this, tr("thread"), text, QMessageBox::Ok);
}

void MainWindow::slotFilterDialog()
{
    if (QDialog::Accepted == filterDlg->exec()) {
        int hexLenght = 0;
        int currentMode = 0;
        uint32_t fromLowHex[100] = {0};
        uint32_t toHighHex[100] = {0};

        currentMode = filterDlg->getFilterMode();
        hexLenght = filterDlg->getFilterParam(fromLowHex, toHighHex);
        if (hexLenght > 0) {
            canThread->setFilterParam(currentMode, fromLowHex, toHighHex, hexLenght);
        }
    }
}

void MainWindow::slotProtocolSelect(int index)
{
    if (0 == index || 3 == index) {
        ui->DIAutoButton->setEnabled(false);
        ui->DIPointTriggerButton->setEnabled(false);
    } else {
        ui->DIAutoButton->setEnabled(true);
        ui->DIPointTriggerButton->setEnabled(true);
    }

    if (index > 0) {
        uint32_t reqcanid;
        uint32_t rspcanid;
    
        if (!autoDiagDlg->getCommCanid(index, &reqcanid, &rspcanid)) {
            QMessageBox::warning(this, tr("warning"), tr("没有配置交互CANID !"));
            return ;
        }
        ui->autoRadioButton->setChecked(true);
        canThread->setDeviceCanid(reqcanid, rspcanid);
        canThread->setAutoResponse(true);
        canThread->setProtocol(index);
    }
}

void MainWindow::keyPressEvent(QKeyEvent *event)
{
    switch (event->key()) {
        case Qt::Key_F2: {
            QString opendir = tr("%1/%2").arg(QDir::currentPath(), RECORD_DIR);
            QDesktopServices::openUrl(QUrl::fromLocalFile(opendir));
            break;
        }
    }

    QMainWindow::keyPressEvent(event);
}

void MainWindow::closeEvent(QCloseEvent * event)
{
    if (QMessageBox::question(this, tr("退出确认"), tr("您确定要退出该应用 ？\t"),
         QMessageBox::Yes, QMessageBox::No) == QMessageBox::Yes) {
        event->accept(); // 不会将事件传递给组件的父组件
    } else {
        event->ignore();
    }
}

