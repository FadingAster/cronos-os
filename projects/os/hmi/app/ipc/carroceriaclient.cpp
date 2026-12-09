#include "carroceriaclient.h"

#include <QDBusArgument>
#include <QDBusPendingCallWatcher>

namespace {

const QString servico = QStringLiteral("org.cronos.Core");
const QString caminho = QStringLiteral("/org/cronos/Core/Body");
const QString interfaceCarroceria = QStringLiteral("org.cronos.Body1");
const QStringList ids = {QStringLiteral("window.front_left"), QStringLiteral("window.front_right"),
                         QStringLiteral("window.rear_left"), QStringLiteral("window.rear_right"),
                         QStringLiteral("trunk")};

QVariantMap desconhecida(const QString &id, const QString &fonte = {})
{
    return {{"id", id}, {"status", "unavailable"}, {"aberta", "unknown"}, {"fonte", fonte},
            {"instante", 0}};
}

// Converte a lista a(ssssx) do Core. Peça ausente, sem leitura ou fora do contrato aparece
// como desconhecida, nunca com um valor anterior.
QVariantList lerPecas(const QDBusMessage &mensagem)
{
    QVariantList pecas;
    for (const QString &id : ids)
        pecas << desconhecida(id);
    if (mensagem.signature() != QLatin1String("a(ssssx)"))
        return pecas;
    const auto lista = mensagem.arguments().at(0).value<QDBusArgument>();
    lista.beginArray();
    while (!lista.atEnd()) {
        QString id, status, aberta, fonte;
        qint64 instante = 0;
        lista.beginStructure();
        lista >> id >> status >> aberta >> fonte >> instante;
        lista.endStructure();
        const qsizetype i = ids.indexOf(id);
        if (i < 0)
            continue;
        const bool valida = status == QLatin1String("available") && instante > 0
            && QStringList{"open", "closed", "unknown"}.contains(aberta);
        pecas[i] = valida ? QVariantMap{{"id", id}, {"status", status}, {"aberta", aberta},
                                        {"fonte", fonte}, {"instante", instante}}
                          : desconhecida(id, fonte);
    }
    lista.endArray();
    return pecas;
}

} // namespace

CarroceriaClient::CarroceriaClient(const QDBusConnection &barramento, int intervaloMs, int prazoMs,
                                   int prazoComandoMs, QObject *pai)
    : QObject(pai), m_barramento(barramento), m_prazoMs(prazoMs), m_prazoComandoMs(prazoComandoMs)
{
    m_pecas = lerPecas({});
    m_barramento.connect(servico, caminho, interfaceCarroceria, QStringLiteral("Changed"), this,
                         SLOT(aoMudar(QDBusMessage)));
    m_relogio.setInterval(intervaloMs);
    connect(&m_relogio, &QTimer::timeout, this, &CarroceriaClient::consultar);
    m_relogio.start();
    consultar();
}

void CarroceriaClient::consultar()
{
    if (m_pendente)
        return; // a leitura anterior ainda não respondeu nem expirou
    if (!m_barramento.isConnected()) {
        definir(SemConexao, lerPecas({}));
        return;
    }
    m_pendente = true;
    const QDBusMessage chamada =
        QDBusMessage::createMethodCall(servico, caminho, interfaceCarroceria, QStringLiteral("ReadBody"));
    auto *espera = new QDBusPendingCallWatcher(m_barramento.asyncCall(chamada, m_prazoMs), this);
    connect(espera, &QDBusPendingCallWatcher::finished, this, [this](QDBusPendingCallWatcher *w) {
        w->deleteLater();
        m_pendente = false;
        const QDBusMessage resposta = w->reply();
        if (resposta.type() == QDBusMessage::ReplyMessage)
            definir(Conectado, lerPecas(resposta));
        else // o Core sem --veiculo-virtual responde UnknownObject
            definir(resposta.errorName() == QLatin1String("org.freedesktop.DBus.Error.UnknownObject")
                        ? SemVeiculo
                        : SemConexao,
                    lerPecas({}));
    });
}

void CarroceriaClient::aoMudar(const QDBusMessage &sinal)
{
    definir(Conectado, lerPecas(sinal));
}

void CarroceriaClient::comandar(const QString &metodo, const QString &id)
{
    if (m_comando == Pendente)
        return; // um comando por vez
    m_acao = metodo;
    m_alvo = id;
    if (m_conexao != Conectado) {
        definirComando(Rejeitado, m_conexao == SemVeiculo ? QStringLiteral("sem_veiculo")
                                                          : QStringLiteral("sem_conexao"));
        return;
    }
    definirComando(Pendente);
    QDBusMessage chamada = QDBusMessage::createMethodCall(servico, caminho, interfaceCarroceria, metodo);
    chamada.setArguments({id});
    auto *espera = new QDBusPendingCallWatcher(m_barramento.asyncCall(chamada, m_prazoComandoMs), this);
    connect(espera, &QDBusPendingCallWatcher::finished, this, [this](QDBusPendingCallWatcher *w) {
        w->deleteLater();
        const QDBusMessage resposta = w->reply();
        const QVariantList a = resposta.arguments();
        const bool noContrato = resposta.type() == QDBusMessage::ReplyMessage
            && resposta.signature() == QLatin1String("ss");
        const QString resultado = noContrato ? a.at(0).toString() : QString();
        if (resultado == QLatin1String("confirmed"))
            definirComando(Confirmado);
        else if (resultado == QLatin1String("sent"))
            definirComando(Enviado);
        else if (resultado == QLatin1String("rejected"))
            definirComando(Rejeitado, a.at(1).toString());
        else // prazo esgotado, Core ausente, id recusado ou resposta fora do contrato
            definirComando(SemConfirmacao);
        consultar(); // o estado exibido vem de uma leitura, não do resultado do comando
    });
}

void CarroceriaClient::definir(Conexao conexao, const QVariantList &pecas)
{
    if (conexao == m_conexao && pecas == m_pecas)
        return;
    m_conexao = conexao;
    m_pecas = pecas;
    emit mudou();
}

void CarroceriaClient::definirComando(Comando comando, const QString &motivo)
{
    m_comando = comando;
    m_motivo = motivo;
    emit comandoMudou();
}
