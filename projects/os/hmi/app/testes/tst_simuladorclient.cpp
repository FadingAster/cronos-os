// Testes do cliente do painel de desenvolvimento (OS-006 e OS-007) contra o cronos-core real.
// Rodar num barramento isolado:
// CRONOS_CORE_BIN=<caminho do cronos-core> dbus-run-session -- ./tst_simuladorclient
#include "simuladorclient.h"

#include <QDBusConnectionInterface>
#include <QProcess>
#include <QTest>

namespace {

QStringList coluna(const SimuladorClient &cliente, const char *campo)
{
    QStringList valores;
    for (const QVariant &porta : cliente.portas())
        valores << porta.toMap().value(campo).toString();
    return valores;
}

QStringList todas(const char *valor)
{
    return QStringList(4, QString::fromLatin1(valor));
}

// Um campo dos quatro vidros e do porta-malas, na ordem do contrato.
QStringList pecas(const SimuladorClient &cliente, const char *campo)
{
    QStringList valores;
    for (const QVariant &peca : cliente.pecas())
        valores << peca.toMap().value(campo).toString();
    return valores;
}

} // namespace

class TesteSimuladorClient : public QObject
{
    Q_OBJECT

    const QString m_core = qEnvironmentVariable("CRONOS_CORE_BIN");
    QProcess m_processo;

    void iniciarCore(const QStringList &argumentos)
    {
        m_processo.start(m_core, argumentos);
        QVERIFY(m_processo.waitForStarted());
        QTRY_VERIFY_WITH_TIMEOUT(QDBusConnection::sessionBus().interface()->isServiceRegistered(
                                     QStringLiteral("org.cronos.Core")),
                                 3000);
    }

private slots:
    void initTestCase()
    {
        QVERIFY2(!m_core.isEmpty(), "defina CRONOS_CORE_BIN");
        QVERIFY2(QDBusConnection::sessionBus().isConnected(), "rode com dbus-run-session");
    }

    void cleanup()
    {
        m_processo.kill();
        m_processo.waitForFinished();
    }

    void estadoInicial()
    {
        iniciarCore({"--veiculo-virtual"});
        SimuladorClient cliente(QDBusConnection::sessionBus(), 100, 300);
        QTRY_COMPARE_WITH_TIMEOUT(cliente.conexao(), SimuladorClient::Conectado, 3000);
        QCOMPARE(coluna(cliente, "id"),
                 (QStringList{"door.front_left", "door.front_right", "door.rear_left",
                              "door.rear_right"}));
        QCOMPARE(coluna(cliente, "aberta"), todas("closed"));
        QCOMPARE(coluna(cliente, "trava"), todas("locked"));
        QVERIFY(cliente.disponivel());
        QVERIFY(cliente.condicaoSegura());
        QCOMPARE(cliente.velocidade(), 0.0);
        QVERIFY(!cliente.soMotorista());
        QCOMPARE(pecas(cliente, "id"),
                 (QStringList{"window.front_left", "window.front_right", "window.rear_left",
                              "window.rear_right", "trunk"}));
        QCOMPARE(pecas(cliente, "aberta"), QStringList(5, "closed"));
        QCOMPARE(pecas(cliente, "obstaculo"), QStringList(5, "false"));
        QVERIFY(cliente.ignicao());
        QVERIFY(cliente.posicaoVidros());
        QVERIFY(cliente.erro().isEmpty());
    }

    void vidrosEPortaMalas()
    {
        // Leitura periódica de 60 s: o painel relê sozinho depois de cada alteração.
        iniciarCore({"--veiculo-virtual"});
        SimuladorClient cliente(QDBusConnection::sessionBus(), 60000, 300);
        QTRY_COMPARE_WITH_TIMEOUT(cliente.conexao(), SimuladorClient::Conectado, 3000);

        cliente.abrirPeca("window.rear_left", true);
        cliente.abrirPeca("trunk", true);
        cliente.definirObstaculo("window.rear_left", true);
        QTRY_COMPARE_WITH_TIMEOUT(pecas(cliente, "obstaculo"),
                                  (QStringList{"false", "false", "true", "false", "false"}), 2000);
        QCOMPARE(pecas(cliente, "aberta"),
                 (QStringList{"closed", "closed", "open", "closed", "open"}));
        cliente.definirIgnicao(false);
        QTRY_VERIFY_WITH_TIMEOUT(!cliente.ignicao(), 2000);

        // Sem a posição informada, a HMI lê desconhecido; o painel continua com o real.
        cliente.definirPosicaoVidros(false);
        QTRY_VERIFY_WITH_TIMEOUT(!cliente.posicaoVidros(), 2000);
        QCOMPARE(pecas(cliente, "aberta").at(2), QStringLiteral("open"));
        QVERIFY(cliente.erro().isEmpty());

        cliente.definirObstaculo("trunk", true);
        QTRY_VERIFY_WITH_TIMEOUT(cliente.erro().contains("não é um vidro"), 2000);
        cliente.abrirPeca("door.front_left", true);
        QTRY_VERIFY_WITH_TIMEOUT(cliente.erro().contains("peça desconhecida"), 2000);
    }

    void alteracoes()
    {
        // Leitura periódica de 60 s: o painel relê sozinho depois de cada alteração.
        iniciarCore({"--veiculo-virtual"});
        SimuladorClient cliente(QDBusConnection::sessionBus(), 60000, 300);
        QTRY_COMPARE_WITH_TIMEOUT(cliente.conexao(), SimuladorClient::Conectado, 3000);

        cliente.chaveDestravar();
        QTRY_COMPARE_WITH_TIMEOUT(coluna(cliente, "trava"), todas("unlocked"), 2000);
        cliente.definirVelocidade(25);
        QTRY_COMPARE_WITH_TIMEOUT(cliente.velocidade(), 25.0, 2000);
        QCOMPARE(coluna(cliente, "trava"), todas("locked")); // travamento automático
        cliente.definirSoMotorista(true);
        QTRY_VERIFY_WITH_TIMEOUT(cliente.soMotorista(), 2000);
        cliente.definirCondicaoSegura(false);
        QTRY_VERIFY_WITH_TIMEOUT(!cliente.condicaoSegura(), 2000);

        // Com a fonte indisponível, a HMI lê desconhecido; o painel continua com o real.
        cliente.abrirPorta("door.rear_left", true);
        cliente.definirDisponivel(false);
        QTRY_VERIFY_WITH_TIMEOUT(!cliente.disponivel(), 2000);
        QCOMPARE(coluna(cliente, "aberta"), (QStringList{"closed", "closed", "open", "closed"}));
        QCOMPARE(coluna(cliente, "trava"), todas("locked"));
        QVERIFY(cliente.erro().isEmpty());
    }

    void alteracaoRecusada()
    {
        iniciarCore({"--veiculo-virtual"});
        SimuladorClient cliente(QDBusConnection::sessionBus(), 100, 300);
        QTRY_COMPARE_WITH_TIMEOUT(cliente.conexao(), SimuladorClient::Conectado, 3000);

        cliente.definirVelocidade(-1);
        QTRY_VERIFY_WITH_TIMEOUT(cliente.erro().contains("velocidade inválida"), 2000);
        QCOMPARE(cliente.velocidade(), 0.0);
        cliente.abrirPorta("door.trunk", true);
        QTRY_VERIFY_WITH_TIMEOUT(cliente.erro().contains("porta desconhecida"), 2000);
        cliente.definirVelocidade(10);
        QTRY_VERIFY_WITH_TIMEOUT(cliente.erro().isEmpty(), 2000); // a seguinte aceita limpa o erro
    }

    void alteracoesEmSequenciaRapida()
    {
        // Como o controle deslizante: 61 velocidades seguidas, sem esperar resposta. Devem ser
        // aplicadas na ordem; a última vale e a passagem pelos 20 km/h trava as portas.
        iniciarCore({"--veiculo-virtual"});
        SimuladorClient cliente(QDBusConnection::sessionBus(), 60000, 300);
        QTRY_COMPARE_WITH_TIMEOUT(cliente.conexao(), SimuladorClient::Conectado, 3000);
        cliente.chaveDestravar();
        for (int kmh = 0; kmh <= 60; ++kmh)
            cliente.definirVelocidade(kmh);
        QTRY_COMPARE_WITH_TIMEOUT(cliente.velocidade(), 60.0, 3000);
        QCOMPARE(coluna(cliente, "trava"), todas("locked"));
        for (int kmh = 60; kmh >= 0; --kmh)
            cliente.definirVelocidade(kmh);
        QTRY_COMPARE_WITH_TIMEOUT(cliente.velocidade(), 0.0, 3000);
        QVERIFY(cliente.erro().isEmpty());
    }

    void mudancaPorOutroCliente()
    {
        // Os comandos da HMI chegam ao painel pelos sinais Changed, sem esperar a leitura de 60 s.
        iniciarCore({"--veiculo-virtual"});
        SimuladorClient cliente(QDBusConnection::sessionBus(), 60000, 300);
        QTRY_COMPARE_WITH_TIMEOUT(cliente.conexao(), SimuladorClient::Conectado, 3000);
        const QDBusMessage destravar = QDBusMessage::createMethodCall(
            "org.cronos.Core", "/org/cronos/Core/Doors", "org.cronos.Doors1", "Unlock");
        QCOMPARE(QDBusConnection::sessionBus().call(destravar).arguments().value(0).toString(),
                 QStringLiteral("confirmed"));
        QTRY_COMPARE_WITH_TIMEOUT(coluna(cliente, "trava"), todas("unlocked"), 2000);

        QDBusMessage abrir = QDBusMessage::createMethodCall(
            "org.cronos.Core", "/org/cronos/Core/Body", "org.cronos.Body1", "Open");
        abrir.setArguments({"window.front_right"});
        QCOMPARE(QDBusConnection::sessionBus().call(abrir).arguments().value(0).toString(),
                 QStringLiteral("confirmed"));
        QTRY_COMPARE_WITH_TIMEOUT(pecas(cliente, "aberta").at(1), QStringLiteral("open"), 2000);
    }

    void coreSemVeiculoVirtual()
    {
        iniciarCore({});
        SimuladorClient cliente(QDBusConnection::sessionBus(), 100, 300);
        QTRY_COMPARE_WITH_TIMEOUT(cliente.conexao(), SimuladorClient::SemVeiculo, 3000);
        QVERIFY(cliente.portas().isEmpty());
        QVERIFY(cliente.pecas().isEmpty());
        cliente.chaveDestravar();
        QTRY_VERIFY_WITH_TIMEOUT(!cliente.erro().isEmpty(), 2000);
    }

    void coreAusenteERecuperacao()
    {
        SimuladorClient cliente(QDBusConnection::sessionBus(), 100, 300);
        QTRY_COMPARE_WITH_TIMEOUT(cliente.conexao(), SimuladorClient::SemConexao, 2000);
        QVERIFY(cliente.portas().isEmpty());

        iniciarCore({"--veiculo-virtual"});
        QTRY_COMPARE_WITH_TIMEOUT(cliente.conexao(), SimuladorClient::Conectado, 3000);
        QCOMPARE(coluna(cliente, "trava"), todas("locked"));
    }
};

QTEST_GUILESS_MAIN(TesteSimuladorClient)
#include "tst_simuladorclient.moc"
