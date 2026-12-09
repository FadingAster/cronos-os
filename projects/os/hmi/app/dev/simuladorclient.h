#pragma once

#include <QDBusConnection>
#include <QDBusMessage>
#include <QObject>
#include <QQueue>
#include <QTimer>
#include <QVariantList>

// Controle do veículo virtual (OS-006) por org.cronos.Simulator1. Ferramenta de
// desenvolvimento: fica fora da HMI do produto e só funciona com o Core em --veiculo-virtual.
// Mostra o estado real do simulador, inclusive o que a fonte indisponível esconde da HMI.
// Portas (OS-006), vidros e porta-malas (OS-007).
class SimuladorClient : public QObject
{
    Q_OBJECT
    Q_PROPERTY(Conexao conexao READ conexao NOTIFY mudou)
    Q_PROPERTY(QVariantList portas READ portas NOTIFY mudou)
    Q_PROPERTY(bool disponivel READ disponivel NOTIFY mudou)
    Q_PROPERTY(bool condicaoSegura READ condicaoSegura NOTIFY mudou)
    Q_PROPERTY(double velocidade READ velocidade NOTIFY mudou)
    Q_PROPERTY(bool soMotorista READ soMotorista NOTIFY mudou)
    Q_PROPERTY(QVariantList pecas READ pecas NOTIFY mudou)
    Q_PROPERTY(bool ignicao READ ignicao NOTIFY mudou)
    Q_PROPERTY(bool posicaoVidros READ posicaoVidros NOTIFY mudou)
    Q_PROPERTY(QString erro READ erro NOTIFY erroMudou)

public:
    enum Conexao { Aguardando, Conectado, SemVeiculo, SemConexao };
    Q_ENUM(Conexao)

    explicit SimuladorClient(const QDBusConnection &barramento, int intervaloMs = 1000,
                             int prazoMs = 500, QObject *pai = nullptr);

    Conexao conexao() const { return m_conexao; }
    // Quatro mapas {id, aberta, trava} na ordem do contrato; vazio sem conexão.
    QVariantList portas() const { return m_portas; }
    bool disponivel() const { return m_disponivel; }
    bool condicaoSegura() const { return m_condicaoSegura; }
    double velocidade() const { return m_velocidade; }
    bool soMotorista() const { return m_soMotorista; }
    // Quatro vidros e o porta-malas: mapas {id, aberta, obstaculo}; vazio sem conexão.
    QVariantList pecas() const { return m_pecas; }
    bool ignicao() const { return m_ignicao; } // chave em MAR
    bool posicaoVidros() const { return m_posicaoVidros; } // o carro informa a posição dos vidros
    QString erro() const { return m_erro; } // erro da última alteração; vazio se aceita

    Q_INVOKABLE void abrirPorta(const QString &id, bool aberta) { alterar("SetDoorOpen", {id, aberta}); }
    Q_INVOKABLE void definirDisponivel(bool sim) { alterar("SetAvailable", {sim}); }
    Q_INVOKABLE void definirCondicaoSegura(bool sim) { alterar("SetSafeCondition", {sim}); }
    Q_INVOKABLE void definirVelocidade(double kmh) { alterar("SetSpeed", {kmh}); }
    Q_INVOKABLE void definirSoMotorista(bool sim) { alterar("SetDriverOnlyUnlock", {sim}); }
    Q_INVOKABLE void chaveTravar() { alterar("PressKeyLock", {}); }
    Q_INVOKABLE void chaveDestravar() { alterar("PressKeyUnlock", {}); }
    Q_INVOKABLE void abrirPeca(const QString &id, bool aberta) { alterar("SetBodyOpen", {id, aberta}); }
    Q_INVOKABLE void definirIgnicao(bool mar) { alterar("SetIgnition", {mar}); }
    Q_INVOKABLE void definirPosicaoVidros(bool sim) { alterar("SetWindowPositionAvailable", {sim}); }
    Q_INVOKABLE void definirObstaculo(const QString &id, bool sim) { alterar("SetWindowObstacle", {id, sim}); }

signals:
    void mudou();
    void erroMudou();

private slots:
    void consultar();

private:
    void alterar(const char *metodo, const QVariantList &argumentos);
    void enviar();
    void ler(Conexao conexao, const QDBusMessage &resposta);

    QDBusConnection m_barramento;
    QTimer m_relogio;
    int m_prazoMs;
    bool m_pendente = false;
    bool m_releitura = false;
    QQueue<QDBusMessage> m_fila; // alterações pendentes; a primeira é a que está no Core
    Conexao m_conexao = Aguardando;
    QVariantList m_portas;
    bool m_disponivel = false;
    bool m_condicaoSegura = false;
    double m_velocidade = 0;
    bool m_soMotorista = false;
    QVariantList m_pecas;
    bool m_ignicao = false;
    bool m_posicaoVidros = false;
    QString m_erro;
};
