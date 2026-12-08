#include "coreclient.h"

#include <QDBusMessage>
#include <QDBusPendingCallWatcher>

#include <cmath>

CoreClient::CoreClient(const QDBusConnection &barramento, int intervaloMs, int prazoMs,
                       QObject *pai)
    : QObject(pai), m_barramento(barramento), m_prazoMs(prazoMs)
{
    m_relogio.setInterval(intervaloMs);
    connect(&m_relogio, &QTimer::timeout, this, &CoreClient::consultar);
    m_relogio.start();
    consultar();
}

void CoreClient::consultar()
{
    if (m_pendente)
        return; // a consulta anterior ainda não respondeu nem expirou
    if (!m_barramento.isConnected()) {
        definir(SemConexao);
        return;
    }
    m_pendente = true;
    const QDBusMessage chamada = QDBusMessage::createMethodCall(
        QStringLiteral("org.cronos.Core"), QStringLiteral("/org/cronos/Core/System"),
        QStringLiteral("org.cronos.System1"), QStringLiteral("ReadUptime"));
    auto *espera = new QDBusPendingCallWatcher(m_barramento.asyncCall(chamada, m_prazoMs), this);
    connect(espera, &QDBusPendingCallWatcher::finished, this, [this](QDBusPendingCallWatcher *w) {
        w->deleteLater();
        m_pendente = false;
        const QDBusMessage resposta = w->reply();
        if (resposta.type() != QDBusMessage::ReplyMessage) {
            definir(SemConexao); // Core ausente, encerrado ou sem responder no prazo
            return;
        }
        // Resposta fora do contrato (ssdssx) conta como dado indisponível.
        const QVariantList a = resposta.arguments();
        const bool noContrato = resposta.signature() == QLatin1String("ssdssx")
            && a.at(0).toString() == QLatin1String("system.uptime");
        const double valor = noContrato ? a.at(2).toDouble() : NAN;
        if (noContrato && a.at(1).toString() == QLatin1String("available")
            && std::isfinite(valor) && valor >= 0)
            definir(Disponivel, valor, a.at(4).toString());
        else
            definir(Indisponivel, 0, noContrato ? a.at(4).toString() : QString());
    });
}

void CoreClient::definir(Estado estado, double uptime, const QString &fonte)
{
    if (estado == m_estado && uptime == m_uptime && fonte == m_fonte)
        return;
    m_estado = estado;
    m_uptime = uptime;
    m_fonte = fonte;
    emit mudou();
}
