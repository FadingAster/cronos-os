// Testes do cliente de vidros e porta-malas (OS-007) contra o cronos-core real com o veículo
// virtual. Rodar num barramento isolado:
// CRONOS_CORE_BIN=<caminho do cronos-core> dbus-run-session -- ./tst_carroceriaclient
#include "carroceriaclient.h"

#include <QDBusConnectionInterface>
#include <QProcess>
#include <QTest>

#include <signal.h>

namespace {

const QString traseiroEsquerdo = QStringLiteral("window.rear_left");
const QString portaMalas = QStringLiteral("trunk");

QStringList todas(const char *valor)
{
    return QStringList(4, QString::fromLatin1(valor));
}

// Um campo dos quatro vidros, na ordem do contrato.
QStringList coluna(const CarroceriaClient &cliente, const char *campo)
{
    QStringList valores;
    for (const QVariant &vidro : cliente.vidros())
        valores << vidro.toMap().value(campo).toString();
    return valores;
}

QString mala(const CarroceriaClient &cliente, const char *campo)
{
    return cliente.portaMalas().value(campo).toString();
}

} // namespace

class TesteCarroceriaClient : public QObject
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
        CarroceriaClient cliente(QDBusConnection::sessionBus(), 100, 300, 1000);
        QTRY_COMPARE_WITH_TIMEOUT(cliente.conexao(), CarroceriaClient::Conectado, 3000);
        QCOMPARE(coluna(cliente, "id"),
                 (QStringList{"window.front_left", "window.front_right", "window.rear_left",
                              "window.rear_right"}));
        QCOMPARE(coluna(cliente, "status"), todas("available"));
        QCOMPARE(coluna(cliente, "aberta"), todas("closed"));
        QCOMPARE(coluna(cliente, "fonte"), todas("simulator"));
        QCOMPARE(mala(cliente, "id"), portaMalas);
        QCOMPARE(mala(cliente, "status"), QStringLiteral("available"));
        QCOMPARE(mala(cliente, "aberta"), QStringLiteral("closed"));
        QVERIFY(cliente.portaMalas().value("instante").toLongLong() > 0);
        QCOMPARE(cliente.comando(), CarroceriaClient::Nenhum);
    }

    void mudancasPeloSinal()
    {
        // Leitura periódica de 60 s: dentro do teste, a mudança só chega pelo sinal Changed.
        iniciarCore({m_virtual});
        CarroceriaClient cliente(QDBusConnection::sessionBus(), 60000, 300, 1000);
        QTRY_COMPARE_WITH_TIMEOUT(cliente.conexao(), CarroceriaClient::Conectado, 3000);

        QVERIFY(simular("SetBodyOpen", {traseiroEsquerdo, true}));
        QVERIFY(simular("SetBodyOpen", {portaMalas, true}));
        QTRY_COMPARE_WITH_TIMEOUT(coluna(cliente, "aberta"),
                                  (QStringList{"closed", "closed", "open", "closed"}), 2000);
        QTRY_COMPARE_WITH_TIMEOUT(mala(cliente, "aberta"), QStringLiteral("open"), 2000);

        QVERIFY(!simular("SetBodyOpen", {"door.front_left", true})); // fora do contrato
    }

    void abrirEFecharVidro()
    {
        iniciarCore({m_virtual});
        CarroceriaClient cliente(QDBusConnection::sessionBus(), 100, 300, 1000);
        QTRY_COMPARE_WITH_TIMEOUT(cliente.conexao(), CarroceriaClient::Conectado, 3000);

        cliente.abrir(traseiroEsquerdo);
        QCOMPARE(cliente.comando(), CarroceriaClient::Pendente);
        QCOMPARE(coluna(cliente, "aberta"), todas("closed")); // nada antecipado
        cliente.fechar(traseiroEsquerdo); // ignorado: um comando por vez
        QCOMPARE(cliente.acao(), QStringLiteral("Open"));
        QCOMPARE(cliente.alvo(), traseiroEsquerdo);
        QTRY_COMPARE_WITH_TIMEOUT(cliente.comando(), CarroceriaClient::Confirmado, 2000);
        QTRY_COMPARE_WITH_TIMEOUT(coluna(cliente, "aberta"),
                                  (QStringList{"closed", "closed", "open", "closed"}), 2000);

        cliente.fechar(traseiroEsquerdo);
        QTRY_COMPARE_WITH_TIMEOUT(cliente.comando(), CarroceriaClient::Confirmado, 2000);
        QCOMPARE(cliente.acao(), QStringLiteral("Close"));
        QTRY_COMPARE_WITH_TIMEOUT(coluna(cliente, "aberta"), todas("closed"), 2000);

        cliente.abrir(QStringLiteral("door.front_left")); // o Core recusa o id com erro
        QTRY_COMPARE_WITH_TIMEOUT(cliente.comando(), CarroceriaClient::SemConfirmacao, 2000);
    }

    void portaMalasSoAbreESoParado()
    {
        iniciarCore({m_virtual});
        CarroceriaClient cliente(QDBusConnection::sessionBus(), 100, 300, 1000);
        QTRY_COMPARE_WITH_TIMEOUT(cliente.conexao(), CarroceriaClient::Conectado, 3000);

        cliente.abrir(portaMalas);
        QTRY_COMPARE_WITH_TIMEOUT(cliente.comando(), CarroceriaClient::Confirmado, 2000);
        QTRY_COMPARE_WITH_TIMEOUT(mala(cliente, "aberta"), QStringLiteral("open"), 2000);
        cliente.fechar(portaMalas);
        QTRY_COMPARE_WITH_TIMEOUT(cliente.comando(), CarroceriaClient::Rejeitado, 2000);
        QCOMPARE(cliente.motivo(), QStringLiteral("not_supported"));

        QVERIFY(simular("SetBodyOpen", {portaMalas, false})); // fechado à mão
        QVERIFY(simular("SetSpeed", {5.0}));
        cliente.abrir(portaMalas);
        QTRY_COMPARE_WITH_TIMEOUT(cliente.comando(), CarroceriaClient::Rejeitado, 2000);
        QCOMPARE(cliente.motivo(), QStringLiteral("vehicle_moving"));
        QTest::qWait(300); // tempo de novas leituras
        QCOMPARE(mala(cliente, "aberta"), QStringLiteral("closed"));
    }

    void vidroSemChaveEmMar()
    {
        iniciarCore({m_virtual});
        CarroceriaClient cliente(QDBusConnection::sessionBus(), 100, 300, 1000);
        QTRY_COMPARE_WITH_TIMEOUT(cliente.conexao(), CarroceriaClient::Conectado, 3000);
        QVERIFY(simular("SetIgnition", {false}));

        cliente.abrir(traseiroEsquerdo);
        QTRY_COMPARE_WITH_TIMEOUT(cliente.comando(), CarroceriaClient::Rejeitado, 2000);
        QCOMPARE(cliente.motivo(), QStringLiteral("ignition_off"));
        QTest::qWait(300);
        QCOMPARE(coluna(cliente, "aberta"), todas("closed"));
    }

    void posicaoDoVidroNaoInformada()
    {
        iniciarCore({m_virtual});
        CarroceriaClient cliente(QDBusConnection::sessionBus(), 100, 300, 1000);
        QTRY_COMPARE_WITH_TIMEOUT(cliente.conexao(), CarroceriaClient::Conectado, 3000);
        QVERIFY(simular("SetWindowPositionAvailable", {false}));

        QTRY_COMPARE_WITH_TIMEOUT(coluna(cliente, "status"), todas("unavailable"), 2000);
        QCOMPARE(coluna(cliente, "aberta"), todas("unknown"));
        QCOMPARE(mala(cliente, "status"), QStringLiteral("available")); // o porta-malas segue lido

        // O mesmo controle funciona, mas o resultado é só "enviado", nunca "confirmado".
        cliente.abrir(traseiroEsquerdo);
        QTRY_COMPARE_WITH_TIMEOUT(cliente.comando(), CarroceriaClient::Enviado, 2000);
        QTest::qWait(300);
        QCOMPARE(coluna(cliente, "aberta"), todas("unknown"));

        QVERIFY(simular("SetWindowPositionAvailable", {true}));
        QTRY_COMPARE_WITH_TIMEOUT(coluna(cliente, "aberta"),
                                  (QStringList{"closed", "closed", "open", "closed"}), 2000);
    }

    void antiesmagamento()
    {
        iniciarCore({m_virtual});
        CarroceriaClient cliente(QDBusConnection::sessionBus(), 100, 300, 1000);
        QTRY_COMPARE_WITH_TIMEOUT(cliente.conexao(), CarroceriaClient::Conectado, 3000);
        QVERIFY(simular("SetBodyOpen", {traseiroEsquerdo, true}));
        QVERIFY(simular("SetWindowObstacle", {traseiroEsquerdo, true}));
        QVERIFY(!simular("SetWindowObstacle", {portaMalas, true})); // não é vidro

        cliente.fechar(traseiroEsquerdo);
        QTRY_COMPARE_WITH_TIMEOUT(cliente.comando(), CarroceriaClient::Rejeitado, 2000);
        QCOMPARE(cliente.motivo(), QStringLiteral("pinch_protection"));
        QTest::qWait(300);
        QCOMPARE(coluna(cliente, "aberta"), (QStringList{"closed", "closed", "open", "closed"}));
    }

    void fonteIndisponivel()
    {
        iniciarCore({m_virtual});
        CarroceriaClient cliente(QDBusConnection::sessionBus(), 100, 300, 1000);
        QTRY_COMPARE_WITH_TIMEOUT(cliente.conexao(), CarroceriaClient::Conectado, 3000);
        QVERIFY(simular("SetAvailable", {false}));

        QTRY_COMPARE_WITH_TIMEOUT(mala(cliente, "status"), QStringLiteral("unavailable"), 2000);
        QCOMPARE(coluna(cliente, "status"), todas("unavailable"));
        QCOMPARE(mala(cliente, "aberta"), QStringLiteral("unknown"));
        QCOMPARE(cliente.conexao(), CarroceriaClient::Conectado); // o Core responde; falta a fonte

        cliente.abrir(portaMalas);
        QTRY_COMPARE_WITH_TIMEOUT(cliente.comando(), CarroceriaClient::Rejeitado, 2000);
        QCOMPARE(cliente.motivo(), QStringLiteral("unavailable"));
    }

    void coreAusente()
    {
        CarroceriaClient cliente(QDBusConnection::sessionBus(), 100, 300, 1000);
        QTRY_COMPARE_WITH_TIMEOUT(cliente.conexao(), CarroceriaClient::SemConexao, 2000);
        QCOMPARE(coluna(cliente, "aberta"), todas("unknown"));
        QCOMPARE(mala(cliente, "aberta"), QStringLiteral("unknown"));
        cliente.abrir(portaMalas);
        QCOMPARE(cliente.comando(), CarroceriaClient::Rejeitado);
        QCOMPARE(cliente.motivo(), QStringLiteral("sem_conexao"));
    }

    void coreSemVeiculoVirtual()
    {
        iniciarCore({});
        CarroceriaClient cliente(QDBusConnection::sessionBus(), 100, 300, 1000);
        QTRY_COMPARE_WITH_TIMEOUT(cliente.conexao(), CarroceriaClient::SemVeiculo, 3000);
        QCOMPARE(coluna(cliente, "status"), todas("unavailable"));
        cliente.fechar(traseiroEsquerdo);
        QCOMPARE(cliente.comando(), CarroceriaClient::Rejeitado);
        QCOMPARE(cliente.motivo(), QStringLiteral("sem_veiculo"));
    }

    void perdaDeConexaoERecuperacao()
    {
        iniciarCore({m_virtual});
        CarroceriaClient cliente(QDBusConnection::sessionBus(), 100, 300, 1000);
        QTRY_COMPARE_WITH_TIMEOUT(cliente.conexao(), CarroceriaClient::Conectado, 3000);
        QVERIFY(simular("SetBodyOpen", {portaMalas, true}));
        QTRY_COMPARE_WITH_TIMEOUT(mala(cliente, "aberta"), QStringLiteral("open"), 2000);

        encerrarCore();
        QTRY_COMPARE_WITH_TIMEOUT(cliente.conexao(), CarroceriaClient::SemConexao, 2000);
        QCOMPARE(mala(cliente, "aberta"), QStringLiteral("unknown")); // nada do estado anterior

        iniciarCore({m_virtual});
        QTRY_COMPARE_WITH_TIMEOUT(cliente.conexao(), CarroceriaClient::Conectado, 3000);
        QCOMPARE(mala(cliente, "aberta"), QStringLiteral("closed")); // estado do novo Core
    }

    void prazoEsgotadoSemSucessoFalso()
    {
        // Com o Core pausado, o comando expira sem sucesso. Ao retomar, o Core ainda executa
        // o pedido que ficou na fila: o efeito aparece pela leitura, e o comando continua
        // sem confirmação.
        iniciarCore({m_virtual});
        CarroceriaClient cliente(QDBusConnection::sessionBus(), 100, 300, 800);
        QTRY_COMPARE_WITH_TIMEOUT(cliente.conexao(), CarroceriaClient::Conectado, 3000);

        ::kill(m_processo.processId(), SIGSTOP);
        cliente.abrir(traseiroEsquerdo);
        QCOMPARE(cliente.comando(), CarroceriaClient::Pendente);
        QTRY_COMPARE_WITH_TIMEOUT(cliente.comando(), CarroceriaClient::SemConfirmacao, 3000);
        QTRY_COMPARE_WITH_TIMEOUT(cliente.conexao(), CarroceriaClient::SemConexao, 2000);
        QCOMPARE(coluna(cliente, "aberta"), todas("unknown"));

        ::kill(m_processo.processId(), SIGCONT);
        QTRY_COMPARE_WITH_TIMEOUT(cliente.conexao(), CarroceriaClient::Conectado, 3000);
        QTRY_COMPARE_WITH_TIMEOUT(coluna(cliente, "aberta"),
                                  (QStringList{"closed", "closed", "open", "closed"}), 2000);
        QCOMPARE(cliente.comando(), CarroceriaClient::SemConfirmacao);
    }
};

QTEST_GUILESS_MAIN(TesteCarroceriaClient)
#include "tst_carroceriaclient.moc"
