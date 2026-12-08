// Testes do cliente D-Bus contra o cronos-core real. Rodar num barramento isolado:
// CRONOS_CORE_BIN=<caminho do cronos-core> dbus-run-session -- ./tst_coreclient
#include "coreclient.h"

#include <QElapsedTimer>
#include <QProcess>
#include <QTest>
#include <QTimer>

#include <signal.h>

class TesteCoreClient : public QObject
{
    Q_OBJECT

    const QString m_core = qEnvironmentVariable("CRONOS_CORE_BIN");
    QProcess m_processo;

    void iniciarCore(const QStringList &argumentos = {})
    {
        m_processo.start(m_core, argumentos);
        QVERIFY(m_processo.waitForStarted());
    }

    void encerrarCore()
    {
        ::kill(m_processo.processId(), SIGCONT); // caso o teste o tenha pausado
        m_processo.kill();
        m_processo.waitForFinished();
    }

private slots:
    void initTestCase()
    {
        QVERIFY2(!m_core.isEmpty(), "defina CRONOS_CORE_BIN");
        QVERIFY2(QDBusConnection::sessionBus().isConnected(), "rode com dbus-run-session");
    }

    void cleanup()
    {
        if (m_processo.state() != QProcess::NotRunning)
            encerrarCore();
    }

    void coreAusenteNoInicio()
    {
        CoreClient cliente(QDBusConnection::sessionBus(), 100, 300);
        QTRY_COMPARE_WITH_TIMEOUT(cliente.estado(), CoreClient::SemConexao, 2000);
        QCOMPARE(cliente.uptime(), 0.0);
    }

    void leituraValidaAvanca()
    {
        iniciarCore();
        CoreClient cliente(QDBusConnection::sessionBus(), 100, 300);
        QTRY_COMPARE_WITH_TIMEOUT(cliente.estado(), CoreClient::Disponivel, 3000);
        QCOMPARE(cliente.fonte(), QStringLiteral("/proc/uptime"));
        const double primeiro = cliente.uptime();
        QVERIFY(primeiro > 0);
        QTRY_VERIFY_WITH_TIMEOUT(cliente.uptime() > primeiro, 3000);
    }

    void fonteIndisponivel()
    {
        iniciarCore({QStringLiteral("/caminho/que/nao/existe")});
        CoreClient cliente(QDBusConnection::sessionBus(), 100, 300);
        QTRY_COMPARE_WITH_TIMEOUT(cliente.estado(), CoreClient::Indisponivel, 3000);
        QCOMPARE(cliente.uptime(), 0.0);
        QCOMPARE(cliente.fonte(), QStringLiteral("/caminho/que/nao/existe"));
    }

    void perdaDeConexaoERecuperacao()
    {
        iniciarCore();
        CoreClient cliente(QDBusConnection::sessionBus(), 100, 300);
        QTRY_COMPARE_WITH_TIMEOUT(cliente.estado(), CoreClient::Disponivel, 3000);
        encerrarCore();
        QTRY_COMPARE_WITH_TIMEOUT(cliente.estado(), CoreClient::SemConexao, 2000);
        QCOMPARE(cliente.uptime(), 0.0); // o último valor não continua como atual
        iniciarCore();
        QTRY_COMPARE_WITH_TIMEOUT(cliente.estado(), CoreClient::Disponivel, 3000);
        QVERIFY(cliente.uptime() > 0);
    }

    void coreTravadoNaoTravaAInterface()
    {
        iniciarCore();
        CoreClient cliente(QDBusConnection::sessionBus(), 100, 300);
        QTRY_COMPARE_WITH_TIMEOUT(cliente.estado(), CoreClient::Disponivel, 3000);

        // Um timer de 16 ms faz o papel dos quadros da interface enquanto o Core está pausado.
        QElapsedTimer relogio;
        qint64 anterior = 0, maiorIntervalo = 0;
        QTimer quadro;
        quadro.setInterval(16);
        connect(&quadro, &QTimer::timeout, this, [&] {
            maiorIntervalo = qMax(maiorIntervalo, relogio.elapsed() - anterior);
            anterior = relogio.elapsed();
        });
        ::kill(m_processo.processId(), SIGSTOP);
        relogio.start();
        quadro.start();
        QTRY_COMPARE_WITH_TIMEOUT(cliente.estado(), CoreClient::SemConexao, 2000);
        QTest::qWait(1000);
        quadro.stop();
        qInfo("Core pausado por %lld ms; maior intervalo entre quadros: %lld ms",
              relogio.elapsed(), maiorIntervalo);
        QVERIFY2(maiorIntervalo < 100, "o laço de eventos ficou bloqueado");

        ::kill(m_processo.processId(), SIGCONT);
        QTRY_COMPARE_WITH_TIMEOUT(cliente.estado(), CoreClient::Disponivel, 3000);
    }
};

QTEST_GUILESS_MAIN(TesteCoreClient)
#include "tst_coreclient.moc"
