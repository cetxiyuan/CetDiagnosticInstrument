#ifndef MAINWINDOW_H
#define MAINWINDOW_H

#include "mycanthread.h"
#include "filterdialog.h"
#include "autodiagnose.h"

#include "cettoolplugincontext.h"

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
    Ui::MainWindow *ui;
    CetToolPluginContext *const m_toolPluginCtx;

    QMap<QString, int> m_mapDevtype;
    QLabel *sendFrameLabel;
    QLabel *recvFrameLabel;
    MyCanThread *canThread;
    FilterDialog *filterDlg;
    AutoDiagnose *autoDiagDlg;
};

#endif // MAINWINDOW_H
