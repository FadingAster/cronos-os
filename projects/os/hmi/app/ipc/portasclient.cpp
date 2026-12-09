#include "portasclient.h"

#include <QDBusArgument>
#include <QDBusPendingCallWatcher>

namespace {

const QString servico = QStringLiteral("org.cronos.Core");
const QString caminho = QStringLiteral("/org/cronos/Core/Doors");
const QString interfacePortas = QStringLiteral("org.cronos.Doors1");
const QStringList ids = {QStringLiteral("door.front_left"), QStringLiteral("door.front_right"),
                         QStringLiteral("door.rear_left"), QStringLiteral("door.rear_right")};

QVariantMap desconhecida(const QString &id, const QString &fonte = {})
{
    return {{"id", id}, {"status", "unavailable"}, {"aberta", "unknown"},
            {"trava", "unknown"}, {"fonte", fonte}, {"instante", 0}};
}

// Converte a lista a(sssssx) do Core. Porta ausente, indisponível ou fora do contrato
// aparece como desconhecida, nunca com um valor anterior.
QVariantList lerPortas(const QDBusMessage &mensagem)
{
    QVariantList portas;
    for (const QString &id : ids)
        portas << desconhecida(id);
    if (mensagem.signature() != QLatin1String("a(sssssx)"))
        return portas;
    const auto lista = mensagem.arguments().at(0).value<QDBusArgument>();
    lista.beginArray();
    while (!lista.atEnd()) {
        QString id, status, aberta, trava, fonte;
        qint64 instante = 0;
        lista.beginStructure();
        lista >> id >> status >> aberta >> trava >> fonte >> instante;
        lista.endStructure();
        const qsizetype i = ids.indexOf(id);
        if (i < 0)
            continue;
        const bool valida = status == QLatin1String("available") && instante > 0
            && QStringList{"open", "closed", "unknown"}.contains(aberta)
            && QStringList{"locked", "unlocked", "unknown"}.contains(trava);
        portas[i] = valida ? QVariantMap{{"id", id}, {"status", status}, {"aberta", aberta},
                                         {"trava", trava}, {"fonte", fonte}, {"instante", instante}}
                           : desconhecida(id, fonte);
    }
    lista.endArray();
    return portas;
}

} // namespace

PortasClient::PortasClient(const QDBusConnection &barramento, int intervaloMs, int prazoMs,
                           int prazoComandoMs, QObject *pai)
    : QObject(pai), m_barramento(barramento), m_prazoMs(prazoMs), m_prazoComandoMs(prazoComandoMs)
{
    m_portas = lerPortas({});
    m_barramento.connect(servico, caminho, interfacePortas, QStringLiteral("Changed"), this,
                         SLOT(aoMudar(QDBusMessage)));
    m_relogio.setInterval(intervaloMs);
    connect(&m_relogio, &QTimer::timeout, this, &PortasClient::consultar);
    m_relogio.start();
    consultar();
}

void PortasClient::consultar()
{
    if (m_pendente)
        return; // a leitura anterior ainda não respondeu nem expirou
    if (!m_barramento.isConnected()) {
        definir(SemConexao, lerPortas({}));
        return;
    }
    m_pendente = true;
    const QDBusMessage chamada =
        QDBusMessage::createMethodCall(servico, caminho, interfacePortas, QStringLiteral("ReadDoors"));
    auto *espera = new QDBusPendingCallWatcher(m_barramento.asyncCall(chamada, m_prazoMs), this);
    connect(espera, &QDBusPendingCallWatcher::finished, this, [this](QDBusPendingCallWatcher *w) {
        w->deleteLater();
        m_pendente = false;
        const QDBusMessage resposta = w->reply();
        if (resposta.type() == QDBusMessage::ReplyMessage)
            definir(Conectado, lerPortas(resposta));
        else // o Core sem --veiculo-virtual responde UnknownObject
            definir(resposta.errorName() == QLatin1String("org.freedesktop.DBus.Error.UnknownObject")
                        ? SemVeiculo
                        : SemConexao,
                    lerPortas({}));
    });
}

void PortasClient::aoMudar(const QDBusMessage &sinal)
{
    definir(Conectado, lerPortas(sinal));
}

void PortasClient::comandar(const QString &metodo)
{
    if (m_comando == Pendente)
        return; // um comando por vez
    m_acao = metodo;
    if (m_conexao != Conectado) {
        definirComando(Rejeitado, m_conexao == SemVeiculo ? QStringLiteral("sem_veiculo")
                                                          : QStringLiteral("sem_conexao"));
        return;
    }
    definirComando(Pendente);
    const QDBusMessage chamada = QDBusMessage::createMethodCall(servico, caminho, interfacePortas, metodo);
    auto *espera = new QDBusPendingCallWatcher(m_barramento.asyncCall(chamada, m_prazoComandoMs), this);
    connect(espera, &QDBusPendingCallWatcher::finished, this, [this](QDBusPendingCallWatcher *w) {
        w->deleteLater();
        const QDBusMessage resposta = w->reply();
        const QVariantList a = resposta.arguments();
        const bool noContrato = resposta.type() == QDBusMessage::ReplyMessage
            && resposta.signature() == QLatin1String("ss");
        if (noContrato && a.at(0).toString() == QLatin1String("confirmed"))
            definirComando(Confirmado);
        else if (noContrato && a.at(0).toString() == QLatin1String("rejected"))
            definirComando(Rejeitado, a.at(1).toString());
        else
            definirComando(SemConfirmacao); // prazo esgotado, Core ausente ou resposta fora do contrato
        consultar(); // o estado exibido vem de uma leitura, não do resultado do comando
    });
}

void PortasClient::definir(Conexao conexao, const QVariantList &portas)
{
    if (conexao == m_conexao && portas == m_portas)
        return;
    m_conexao = conexao;
    m_portas = portas;
    emit mudou();
}

void PortasClient::definirComando(Comando comando, const QString &motivo)
{
    m_comando = comando;
    m_motivo = motivo;
    emit comandoMudou();
}
