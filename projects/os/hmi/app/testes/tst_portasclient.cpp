// Testes do cliente de portas (OS-005) contra o cronos-core real com o veículo virtual.
// Rodar num barramento isolado:
// CRONOS_CORE_BIN=<caminho do cronos-core> dbus-run-session -- ./tst_portasclient
#include "portasclient.h"

#include <QDBusConnectionInterface>
#include <QProcess>
#include <QTest>

#include <signal.h>

namespace {

QStringList todas(const char *valor)
{
    return QStringList(4, QString::fromLatin1(valor));
}

QStringList coluna(const PortasClient &cliente, const char *campo)
{
    QStringList valores;
    for (const QVariant &porta : cliente.portas())
        valores << porta.toMap().value(campo).toString();
    return valores;
}

} // namespace

class TestePortasClient : public QObject
{
    Q_OBJECT

    const QString m_core = qEnvironmentVariable("CRONOS_CORE_BIN");
    const QString m_virtual = QStringLiteral("--veiculo-virtual");
    QProcess m_processo;

    void iniciarCore(const QStringList &argumentos)
    {
        m_processo.start(m_core, argumentos);
        QVERIFY(m_processo.waitForStarted());
        QTRY_VERIFY_WITH_TIMEOUT(QDBusConnection::sessionBus().interface()->isServiceRegistered(
                                     QStringLiteral("org.cronos.Core")),
                                 3000);
    }

    void encerrarCore()
    {
        ::kill(m_processo.processId(), SIGCONT); // caso o teste o tenha pausado
        m_processo.kill();
        m_processo.waitForFinished();
    }

    // Altera o veículo virtual pela interface de testes do Core. Devolve se o Core aceitou.
    static bool simular(const QString &metodo, const QVariantList &argumentos)
    {
        QDBusMessage chamada = QDBusMessage::createMethodCall(
            QStringLiteral("org.cronos.Core"), QStringLiteral("/org/cronos/Core/Simulator"),
            QStringLiteral("org.cronos.Simulator1"), metodo);
        chamada.setArguments(argumentos);
        return QDBusConnection::sessionBus().call(chamada, QDBus::Block, 1000).type()
            == QDBusMessage::ReplyMessage;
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

    void estadoInicial()
    {
        iniciarCore({m_virtual});
        PortasClient cliente(QDBusConnection::sessionBus(), 100, 300, 1000);
        QTRY_COMPARE_WITH_TIMEOUT(cliente.conexao(), PortasClient::Conectado, 3000);
        QCOMPARE(coluna(cliente, "id"),
                 (QStringList{"door.front_left", "door.front_right", "door.rear_left",
                              "door.rear_right"}));
        QCOMPARE(coluna(cliente, "status"), todas("available"));
        QCOMPARE(coluna(cliente, "aberta"), todas("closed"));
        QCOMPARE(coluna(cliente, "trava"), todas("locked"));
        QCOMPARE(coluna(cliente, "fonte"), todas("simulator"));
        for (const QVariant &porta : cliente.portas())
            QVERIFY(porta.toMap().value("instante").toLongLong() > 0);
        QCOMPARE(cliente.comando(), PortasClient::Nenhum);
    }

    void portasMudamPeloSinal()
    {
        // Leitura periódica de 60 s: dentro do teste, a mudança só chega pelo sinal Changed.
        iniciarCore({m_virtual});
        PortasClient cliente(QDBusConnection::sessionBus(), 60000, 300, 1000);
        QTRY_COMPARE_WITH_TIMEOUT(cliente.conexao(), PortasClient::Conectado, 3000);

        QVERIFY(simular("SetDoorOpen", {"door.rear_left", true}));
        QTRY_COMPARE_WITH_TIMEOUT(coluna(cliente, "aberta"),
                                  (QStringList{"closed", "closed", "open", "closed"}), 2000);
        QVERIFY(simular("SetDoorOpen", {"door.front_right", true}));
        QVERIFY(simular("SetDoorOpen", {"door.rear_left", false}));
        QTRY_COMPARE_WITH_TIMEOUT(coluna(cliente, "aberta"),
                                  (QStringList{"closed", "open", "closed", "closed"}), 2000);
        QCOMPARE(coluna(cliente, "trava"), todas("locked"));

        QVERIFY(!simular("SetDoorOpen", {"door.trunk", true})); // porta fora do contrato
    }

    void travarEDestravar()
    {
        iniciarCore({m_virtual});
        PortasClient cliente(QDBusConnection::sessionBus(), 100, 300, 1000);
        QTRY_COMPARE_WITH_TIMEOUT(cliente.conexao(), PortasClient::Conectado, 3000);

        cliente.destravar();
        QCOMPARE(cliente.comando(), PortasClient::Pendente);
        QCOMPARE(coluna(cliente, "trava"), todas("locked")); // nada antecipado
        cliente.travar(); // ignorado: um comando por vez
        QCOMPARE(cliente.acao(), QStringLiteral("Unlock"));
        QTRY_COMPARE_WITH_TIMEOUT(cliente.comando(), PortasClient::Confirmado, 2000);
        QTRY_COMPARE_WITH_TIMEOUT(coluna(cliente, "trava"), todas("unlocked"), 2000);

        cliente.travar();
        QTRY_COMPARE_WITH_TIMEOUT(cliente.comando(), PortasClient::Confirmado, 2000);
        QCOMPARE(cliente.acao(), QStringLiteral("Lock"));
        QTRY_COMPARE_WITH_TIMEOUT(coluna(cliente, "trava"), todas("locked"), 2000);
    }

    void rejeitadoSemCondicaoSegura()
    {
        iniciarCore({m_virtual});
        PortasClient cliente(QDBusConnection::sessionBus(), 100, 300, 1000);
        QTRY_COMPARE_WITH_TIMEOUT(cliente.conexao(), PortasClient::Conectado, 3000);
        QVERIFY(simular("SetSafeCondition", {false}));

        cliente.destravar();
        QTRY_COMPARE_WITH_TIMEOUT(cliente.comando(), PortasClient::Rejeitado, 2000);
        QCOMPARE(cliente.motivo(), QStringLiteral("unsafe_condition"));
        QTest::qWait(300); // tempo de novas leituras
        QCOMPARE(coluna(cliente, "trava"), todas("locked"));
    }

    void fonteIndisponivel()
    {
        iniciarCore({m_virtual});
        PortasClient cliente(QDBusConnection::sessionBus(), 100, 300, 1000);
        QTRY_COMPARE_WITH_TIMEOUT(cliente.conexao(), PortasClient::Conectado, 3000);
        QVERIFY(simular("SetDoorOpen", {"door.front_left", true}));
        QVERIFY(simular("SetAvailable", {false}));

        QTRY_COMPARE_WITH_TIMEOUT(coluna(cliente, "status"), todas("unavailable"), 2000);
        QCOMPARE(coluna(cliente, "aberta"), todas("unknown"));
        QCOMPARE(coluna(cliente, "trava"), todas("unknown"));
        QCOMPARE(coluna(cliente, "fonte"), todas("simulator"));
        QCOMPARE(cliente.conexao(), PortasClient::Conectado); // o Core responde; falta a fonte

        cliente.travar();
        QTRY_COMPARE_WITH_TIMEOUT(cliente.comando(), PortasClient::Rejeitado, 2000);
        QCOMPARE(cliente.motivo(), QStringLiteral("unavailable"));

        QVERIFY(simular("SetAvailable", {true}));
        QTRY_COMPARE_WITH_TIMEOUT(coluna(cliente, "status"), todas("available"), 2000);
        QCOMPARE(coluna(cliente, "aberta"), (QStringList{"open", "closed", "closed", "closed"}));
        QCOMPARE(coluna(cliente, "trava"), todas("locked"));
    }

    void travamentoAutomatico()
    {
        // Leitura periódica de 60 s: o travamento automático chega pelo sinal Changed.
        iniciarCore({m_virtual});
        PortasClient cliente(QDBusConnection::sessionBus(), 60000, 300, 1000);
        QTRY_COMPARE_WITH_TIMEOUT(cliente.conexao(), PortasClient::Conectado, 3000);
        cliente.destravar();
        QTRY_COMPARE_WITH_TIMEOUT(coluna(cliente, "trava"), todas("unlocked"), 2000);

        QVERIFY(!simular("SetSpeed", {-1.0})); // velocidade inválida é recusada
        QVERIFY(simular("SetSpeed", {15.0}));
        QTest::qWait(200);
        QCOMPARE(coluna(cliente, "trava"), todas("unlocked"));
        QVERIFY(simular("SetSpeed", {25.0}));
        QTRY_COMPARE_WITH_TIMEOUT(coluna(cliente, "trava"), todas("locked"), 2000);
    }

    void chaveDestravaSoOMotorista()
    {
        iniciarCore({m_virtual});
        PortasClient cliente(QDBusConnection::sessionBus(), 100, 300, 1000);
        QTRY_COMPARE_WITH_TIMEOUT(cliente.conexao(), PortasClient::Conectado, 3000);

        QVERIFY(simular("PressKeyUnlock", {})); // padrão: destrava as quatro
        QTRY_COMPARE_WITH_TIMEOUT(coluna(cliente, "trava"), todas("unlocked"), 2000);
        QVERIFY(simular("PressKeyLock", {}));
        QTRY_COMPARE_WITH_TIMEOUT(coluna(cliente, "trava"), todas("locked"), 2000);

        QVERIFY(simular("SetDriverOnlyUnlock", {true}));
        QVERIFY(simular("PressKeyUnlock", {}));
        QTRY_COMPARE_WITH_TIMEOUT(coluna(cliente, "trava"),
                                  (QStringList{"unlocked", "locked", "locked", "locked"}), 2000);
        QVERIFY(simular("PressKeyUnlock", {}));
        QTRY_COMPARE_WITH_TIMEOUT(coluna(cliente, "trava"), todas("unlocked"), 2000);
    }

    void coreAusente()
    {
        PortasClient cliente(QDBusConnection::sessionBus(), 100, 300, 1000);
        QTRY_COMPARE_WITH_TIMEOUT(cliente.conexao(), PortasClient::SemConexao, 2000);
        QCOMPARE(coluna(cliente, "aberta"), todas("unknown"));
        cliente.destravar();
        QCOMPARE(cliente.comando(), PortasClient::Rejeitado);
        QCOMPARE(cliente.motivo(), QStringLiteral("sem_conexao"));
    }

    void coreSemVeiculoVirtual()
    {
        iniciarCore({});
        PortasClient cliente(QDBusConnection::sessionBus(), 100, 300, 1000);
        QTRY_COMPARE_WITH_TIMEOUT(cliente.conexao(), PortasClient::SemVeiculo, 3000);
        QCOMPARE(coluna(cliente, "status"), todas("unavailable"));
        cliente.travar();
        QCOMPARE(cliente.comando(), PortasClient::Rejeitado);
        QCOMPARE(cliente.motivo(), QStringLiteral("sem_veiculo"));
        QVERIFY(!simular("SetAvailable", {true})); // o controle do simulador também não existe
    }

    void perdaDeConexaoERecuperacao()
    {
        iniciarCore({m_virtual});
        PortasClient cliente(QDBusConnection::sessionBus(), 100, 300, 1000);
        QTRY_COMPARE_WITH_TIMEOUT(cliente.conexao(), PortasClient::Conectado, 3000);
        QVERIFY(simular("SetDoorOpen", {"door.rear_right", true}));
        QTRY_COMPARE_WITH_TIMEOUT(coluna(cliente, "aberta").at(3), QStringLiteral("open"), 2000);

        encerrarCore();
        QTRY_COMPARE_WITH_TIMEOUT(cliente.conexao(), PortasClient::SemConexao, 2000);
        QCOMPARE(coluna(cliente, "aberta"), todas("unknown")); // nada do estado anterior

        iniciarCore({m_virtual});
        QTRY_COMPARE_WITH_TIMEOUT(cliente.conexao(), PortasClient::Conectado, 3000);
        QCOMPARE(coluna(cliente, "aberta"), todas("closed")); // estado do novo Core
    }

    void prazoEsgotadoSemSucessoFalso()
    {
        // Com o Core pausado, o comando expira sem sucesso. Ao retomar, o Core ainda executa
        // o pedido que ficou na fila: o efeito aparece pela leitura, e o comando continua
        // sem confirmação.
        iniciarCore({m_virtual});
        PortasClient cliente(QDBusConnection::sessionBus(), 100, 300, 800);
        QTRY_COMPARE_WITH_TIMEOUT(cliente.conexao(), PortasClient::Conectado, 3000);

        ::kill(m_processo.processId(), SIGSTOP);
        cliente.destravar();
        QCOMPARE(cliente.comando(), PortasClient::Pendente);
        QTRY_COMPARE_WITH_TIMEOUT(cliente.comando(), PortasClient::SemConfirmacao, 3000);
        QTRY_COMPARE_WITH_TIMEOUT(cliente.conexao(), PortasClient::SemConexao, 2000);
        QCOMPARE(coluna(cliente, "trava"), todas("unknown"));

        ::kill(m_processo.processId(), SIGCONT);
        QTRY_COMPARE_WITH_TIMEOUT(cliente.conexao(), PortasClient::Conectado, 3000);
        QTRY_COMPARE_WITH_TIMEOUT(coluna(cliente, "trava"), todas("unlocked"), 2000);
        QCOMPARE(cliente.comando(), PortasClient::SemConfirmacao);
    }

    void semRepeticaoAposReinicio()
    {
        // Comando expirado com o Core pausado e depois encerrado: o novo Core não recebe o
        // pedido de novo, e as portas seguem no estado inicial (travadas).
        iniciarCore({m_virtual});
        PortasClient cliente(QDBusConnection::sessionBus(), 100, 300, 800);
        QTRY_COMPARE_WITH_TIMEOUT(cliente.conexao(), PortasClient::Conectado, 3000);

        ::kill(m_processo.processId(), SIGSTOP);
        cliente.destravar();
        QTRY_COMPARE_WITH_TIMEOUT(cliente.comando(), PortasClient::SemConfirmacao, 3000);
        encerrarCore();
        QTRY_COMPARE_WITH_TIMEOUT(cliente.conexao(), PortasClient::SemConexao, 2000);

        iniciarCore({m_virtual});
        QTRY_COMPARE_WITH_TIMEOUT(cliente.conexao(), PortasClient::Conectado, 3000);
        QTest::qWait(500);
        QCOMPARE(coluna(cliente, "trava"), todas("locked"));
        QCOMPARE(cliente.comando(), PortasClient::SemConfirmacao);
    }
};

QTEST_GUILESS_MAIN(TestePortasClient)
#include "tst_portasclient.moc"
