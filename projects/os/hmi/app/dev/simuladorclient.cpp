#include "simuladorclient.h"

#include <QDBusArgument>
#include <QDBusPendingCallWatcher>

namespace {

const QString servico = QStringLiteral("org.cronos.Core");
const QString caminho = QStringLiteral("/org/cronos/Core/Simulator");
const QString interfaceSimulador = QStringLiteral("org.cronos.Simulator1");
const QString semObjeto = QStringLiteral("org.freedesktop.DBus.Error.UnknownObject");

} // namespace

SimuladorClient::SimuladorClient(const QDBusConnection &barramento, int intervaloMs, int prazoMs,
                                 QObject *pai)
    : QObject(pai), m_barramento(barramento), m_prazoMs(prazoMs)
{
    // Mudança feita por outro cliente (a HMI travando ou abrindo um vidro, por exemplo) chega
    // pelos sinais das portas e da carroceria.
    m_barramento.connect(servico, QStringLiteral("/org/cronos/Core/Doors"),
                         QStringLiteral("org.cronos.Doors1"), QStringLiteral("Changed"), this,
                         SLOT(consultar()));
    m_barramento.connect(servico, QStringLiteral("/org/cronos/Core/Body"),
                         QStringLiteral("org.cronos.Body1"), QStringLiteral("Changed"), this,
                         SLOT(consultar()));
    m_relogio.setInterval(intervaloMs);
    connect(&m_relogio, &QTimer::timeout, this, &SimuladorClient::consultar);
    m_relogio.start();
    consultar();
}

void SimuladorClient::consultar()
{
    if (m_pendente) {
        m_releitura = true; // a leitura em curso pode ser anterior à mudança
        return;
    }
    if (!m_barramento.isConnected()) {
        ler(SemConexao, {});
        return;
    }
    m_pendente = true;
    m_releitura = false;
    const QDBusMessage chamada =
        QDBusMessage::createMethodCall(servico, caminho, interfaceSimulador, QStringLiteral("ReadState"));
    auto *espera = new QDBusPendingCallWatcher(m_barramento.asyncCall(chamada, m_prazoMs), this);
    connect(espera, &QDBusPendingCallWatcher::finished, this, [this](QDBusPendingCallWatcher *w) {
        w->deleteLater();
        m_pendente = false;
        const QDBusMessage resposta = w->reply();
        if (resposta.type() == QDBusMessage::ReplyMessage)
            ler(Conectado, resposta);
        else
            ler(resposta.errorName() == semObjeto ? SemVeiculo : SemConexao, {});
        if (m_releitura)
            consultar();
    });
}

void SimuladorClient::alterar(const char *metodo, const QVariantList &argumentos)
{
    QDBusMessage chamada = QDBusMessage::createMethodCall(servico, caminho, interfaceSimulador,
                                                          QString::fromLatin1(metodo));
    chamada.setArguments(argumentos);
    m_fila.enqueue(chamada);
    if (m_fila.size() == 1)
        enviar();
}

// Uma alteração por vez, na ordem pedida: o zbus 4 despacha cada chamada numa tarefa
// própria, e várias seguidas (o controle deslizante da velocidade) podem chegar fora de ordem.
void SimuladorClient::enviar()
{
    auto *espera = new QDBusPendingCallWatcher(m_barramento.asyncCall(m_fila.head(), m_prazoMs), this);
    connect(espera, &QDBusPendingCallWatcher::finished, this, [this](QDBusPendingCallWatcher *w) {
        w->deleteLater();
        const QDBusMessage resposta = w->reply();
        m_erro = resposta.type() == QDBusMessage::ReplyMessage ? QString() : resposta.errorMessage();
        emit erroMudou();
        m_fila.dequeue();
        if (!m_fila.isEmpty())
            enviar();
        else
            consultar(); // velocidade e opções não geram sinal; o painel relê
    });
}

// Converte a resposta a(sss)bbdba(ssb)bb de ReadState. Fora do contrato ou sem conexão, o
// painel fica sem portas nem peças e com tudo desligado, nunca com o valor anterior.
void SimuladorClient::ler(Conexao conexao, const QDBusMessage &resposta)
{
    QVariantList portas, pecas;
    bool disponivel = false, condicaoSegura = false, soMotorista = false;
    bool ignicao = false, posicaoVidros = false;
    double velocidade = 0;
    if (conexao == Conectado && resposta.signature() == QLatin1String("a(sss)bbdba(ssb)bb")) {
        const QVariantList a = resposta.arguments();
        const auto listaPortas = a.at(0).value<QDBusArgument>();
        listaPortas.beginArray();
        while (!listaPortas.atEnd()) {
            QString id, aberta, trava;
            listaPortas.beginStructure();
            listaPortas >> id >> aberta >> trava;
            listaPortas.endStructure();
            portas << QVariantMap{{"id", id}, {"aberta", aberta}, {"trava", trava}};
        }
        listaPortas.endArray();
        disponivel = a.at(1).toBool();
        condicaoSegura = a.at(2).toBool();
        velocidade = a.at(3).toDouble();
        soMotorista = a.at(4).toBool();
        const auto listaPecas = a.at(5).value<QDBusArgument>();
        listaPecas.beginArray();
        while (!listaPecas.atEnd()) {
            QString id, aberta;
            bool obstaculo = false;
            listaPecas.beginStructure();
            listaPecas >> id >> aberta >> obstaculo;
            listaPecas.endStructure();
            pecas << QVariantMap{{"id", id}, {"aberta", aberta}, {"obstaculo", obstaculo}};
        }
        listaPecas.endArray();
        ignicao = a.at(6).toBool();
        posicaoVidros = a.at(7).toBool();
    } else if (conexao == Conectado) {
        conexao = SemConexao; // resposta fora do contrato
    }
    if (conexao == m_conexao && portas == m_portas && disponivel == m_disponivel
        && condicaoSegura == m_condicaoSegura && velocidade == m_velocidade
        && soMotorista == m_soMotorista && pecas == m_pecas && ignicao == m_ignicao
        && posicaoVidros == m_posicaoVidros)
        return;
    m_conexao = conexao;
    m_portas = portas;
    m_disponivel = disponivel;
    m_condicaoSegura = condicaoSegura;
    m_velocidade = velocidade;
    m_soMotorista = soMotorista;
    m_pecas = pecas;
    m_ignicao = ignicao;
    m_posicaoVidros = posicaoVidros;
    emit mudou();
}
