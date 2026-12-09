#pragma once

#include <QDBusConnection>
#include <QObject>
#include <QTimer>

// Consulta o uptime no Cronos Core por D-Bus a cada intervalo, sem bloquear a interface.
// Fora do estado Disponivel, uptime volta a 0 para que o último valor não pareça atual.
class CoreClient : public QObject
{
    Q_OBJECT
    Q_PROPERTY(Estado estado READ estado NOTIFY mudou)
    Q_PROPERTY(double uptime READ uptime NOTIFY mudou)
    Q_PROPERTY(QString fonte READ fonte NOTIFY mudou)

public:
    enum Estado { Aguardando, Disponivel, Indisponivel, SemConexao };
    Q_ENUM(Estado)

    explicit CoreClient(const QDBusConnection &barramento, int intervaloMs = 1000,
                        int prazoMs = 500, QObject *pai = nullptr);

    Estado estado() const { return m_estado; }
    double uptime() const { return m_uptime; }
    QString fonte() const { return m_fonte; }

signals:
    void mudou();

private:
    void consultar();
    void definir(Estado estado, double uptime = 0, const QString &fonte = {});

    QDBusConnection m_barramento;
    QTimer m_relogio;
    int m_prazoMs;
    bool m_pendente = false;
    Estado m_estado = Aguardando;
    double m_uptime = 0;
    QString m_fonte;
};
