#ifndef MAINWINDOW_H
#define MAINWINDOW_H

#include "mycanthread.h"
#include "filterdialog.h"
#include "autodiagnose.h"

#include "cetlogmanagerinterface.h"
#include "cetlicenseinterface.h"
#include "cetupdateinterface.h"
#include "cetprogressinterface.h"

#include <QMainWindow>
#include <QLabel>
#include <QMap>

namespace Ui {
class MainWindow;
}

class MainWindow : public QMainWindow
{
    Q_OBJECT

public:
    explicit MainWindow(QWidget *parent = 0);
    ~MainWindow();

protected:
    void keyPressEvent(QKeyEvent *event);
    void closeEvent(QCloseEvent * event);

public slots:
    void slotActivateDialog();
    void slotStyleActions(QAction *action);
    void slotControlDevice();
    void slotSaveLog();
    void slotClearLog();
    void slotClearCountButton();
    void slotRadioButton();
    void slotControlAutoDiagnose();
    void slotShowLog(const QString &info);
    void slotBaudrateIndex(int index);
    void slotTimeComboBox(int index);
    void slotCaseHexComboBox(int index);
    void slotErrorInfo(int error, const QString &extend);
    void slotFilterDialog();
    void slotProtocolSelect(int index);

private:
    QObject *loadPlugin(const QString &dllname);
    void initFeaturesPlugin();

private:
    Ui::MainWindow *ui;
    CetLogManagerInterface *m_cetLogManagerInterface;

    QMap<QString, int> m_mapDevtype;
    QLabel *sendFrameLabel;
    QLabel *recvFrameLabel;
    MyCanThread *canThread;
    FilterDialog *filterDlg;
    AutoDiagnose *autoDiagDlg;
    
    CetLicenseInterface *m_cetLicenseInterface;
    CetUpdateInterface *m_cetUpdateInterface;
    CetProgressInterface *m_cetProgressInterface;
};

#endif // MAINWINDOW_H
