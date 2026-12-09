#pragma once

#include <QDBusConnection>
#include <QDBusMessage>
#include <QObject>
#include <QTimer>
#include <QVariantList>

// Portas e travas do veículo no Cronos Core (OS-005), por D-Bus e sem bloquear a interface.
// O estado vem só de leituras: ReadDoors a cada intervalo, que também revela Core ausente ou
// travado, e o sinal Changed. Um comando por vez, sem repetição automática. Sucesso só com a
// confirmação do Core; o estado exibido nunca é antecipado pelo comando.
class PortasClient : public QObject
{
    Q_OBJECT
    Q_PROPERTY(Conexao conexao READ conexao NOTIFY mudou)
    Q_PROPERTY(QVariantList portas READ portas NOTIFY mudou)
    Q_PROPERTY(Comando comando READ comando NOTIFY comandoMudou)
    Q_PROPERTY(QString acao READ acao NOTIFY comandoMudou)
    Q_PROPERTY(QString motivo READ motivo NOTIFY comandoMudou)

public:
    enum Conexao { Aguardando, Conectado, SemVeiculo, SemConexao };
    Q_ENUM(Conexao)
    enum Comando { Nenhum, Pendente, Confirmado, Rejeitado, SemConfirmacao };
    Q_ENUM(Comando)

    explicit PortasClient(const QDBusConnection &barramento, int intervaloMs = 1000,
                          int prazoMs = 500, int prazoComandoMs = 2000, QObject *pai = nullptr);

    Conexao conexao() const { return m_conexao; }
    // Sempre quatro mapas {id, status, aberta, trava, fonte, instante}, na ordem do contrato.
    QVariantList portas() const { return m_portas; }
    Comando comando() const { return m_comando; }
    QString acao() const { return m_acao; } // "Lock" ou "Unlock"
    QString motivo() const { return m_motivo; }

    Q_INVOKABLE void travar() { comandar(QStringLiteral("Lock")); }
    Q_INVOKABLE void destravar() { comandar(QStringLiteral("Unlock")); }

signals:
    void mudou();
    void comandoMudou();

private slots:
    void aoMudar(const QDBusMessage &sinal);

private:
    void consultar();
    void comandar(const QString &metodo);
    void definir(Conexao conexao, const QVariantList &portas);
    void definirComando(Comando comando, const QString &motivo = {});

    QDBusConnection m_barramento;
    QTimer m_relogio;
    int m_prazoMs;
    int m_prazoComandoMs;
    bool m_pendente = false;
    Conexao m_conexao = Aguardando;
    QVariantList m_portas;
    Comando m_comando = Nenhum;
    QString m_acao;
    QString m_motivo;
};
