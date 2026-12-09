#pragma once

#include <QDBusConnection>
#include <QDBusMessage>
#include <QObject>
#include <QTimer>
#include <QVariantList>
#include <QVariantMap>

// Vidros e porta-malas no Cronos Core (OS-007), por D-Bus e sem bloquear a interface.
// Mesmo ciclo do PortasClient: estado só de leituras (ReadBody periódico e o sinal Changed),
// um comando por vez, sem repetição automática e sem antecipar o estado. Diferença: sem a
// posição do vidro informada, o Core responde "enviado", que nunca é mostrado como sucesso.
// shortcut: copia o ciclo de conexão do PortasClient; extrair uma base comum no terceiro cliente.
class CarroceriaClient : public QObject
{
    Q_OBJECT
    Q_PROPERTY(Conexao conexao READ conexao NOTIFY mudou)
    Q_PROPERTY(QVariantList vidros READ vidros NOTIFY mudou)
    Q_PROPERTY(QVariantMap portaMalas READ portaMalas NOTIFY mudou)
    Q_PROPERTY(Comando comando READ comando NOTIFY comandoMudou)
    Q_PROPERTY(QString acao READ acao NOTIFY comandoMudou)
    Q_PROPERTY(QString alvo READ alvo NOTIFY comandoMudou)
    Q_PROPERTY(QString motivo READ motivo NOTIFY comandoMudou)

public:
    enum Conexao { Aguardando, Conectado, SemVeiculo, SemConexao };
    Q_ENUM(Conexao)
    enum Comando { Nenhum, Pendente, Confirmado, Enviado, Rejeitado, SemConfirmacao };
    Q_ENUM(Comando)

    explicit CarroceriaClient(const QDBusConnection &barramento, int intervaloMs = 1000,
                              int prazoMs = 500, int prazoComandoMs = 2000, QObject *pai = nullptr);

    Conexao conexao() const { return m_conexao; }
    // Mapas {id, status, aberta, fonte, instante}: quatro vidros na ordem do contrato.
    QVariantList vidros() const { return m_pecas.mid(0, 4); }
    QVariantMap portaMalas() const { return m_pecas.at(4).toMap(); }
    Comando comando() const { return m_comando; }
    QString acao() const { return m_acao; } // "Open" ou "Close"
    QString alvo() const { return m_alvo; } // id do vidro ou "trunk"
    QString motivo() const { return m_motivo; }

    Q_INVOKABLE void abrir(const QString &id) { comandar(QStringLiteral("Open"), id); }
    Q_INVOKABLE void fechar(const QString &id) { comandar(QStringLiteral("Close"), id); }

signals:
    void mudou();
    void comandoMudou();

private slots:
    void aoMudar(const QDBusMessage &sinal);

private:
    void consultar();
    void comandar(const QString &metodo, const QString &id);
    void definir(Conexao conexao, const QVariantList &pecas);
    void definirComando(Comando comando, const QString &motivo = {});

    QDBusConnection m_barramento;
    QTimer m_relogio;
    int m_prazoMs;
    int m_prazoComandoMs;
    bool m_pendente = false;
    Conexao m_conexao = Aguardando;
    QVariantList m_pecas;
    Comando m_comando = Nenhum;
    QString m_acao;
    QString m_alvo;
    QString m_motivo;
};
