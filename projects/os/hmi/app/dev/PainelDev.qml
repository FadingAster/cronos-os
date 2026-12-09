import QtQuick
import QtQuick.Window
import CronosDev

// Painel de desenvolvimento (OS-006): altera o veículo virtual e injeta falhas pelo
// org.cronos.Simulator1. Mostra o estado real do simulador; a HMI mostra o que ela lê.
Window {
    id: janela
    width: 640
    height: 720
    visible: true
    title: "Cronos OS · painel de desenvolvimento"
    color: "#211933"

    readonly property var nomes: ({
        "door.front_left": "Dianteira esquerda",
        "door.front_right": "Dianteira direita",
        "door.rear_left": "Traseira esquerda",
        "door.rear_right": "Traseira direita"
    })

    function textoConexao() {
        switch (Simulador.conexao) {
        case Simulador.Conectado: return "Conectado ao veículo virtual"
        case Simulador.SemVeiculo: return "Core sem --veiculo-virtual"
        case Simulador.SemConexao: return "Sem conexão com o Core"
        default: return "Aguardando o Core"
        }
    }

    component Botao: Rectangle {
        id: botao
        property string texto
        property bool ativo // estado ligado, para os botões de opção
        signal acionado

        width: 140
        height: 44
        radius: 8
        color: ativo ? "#F2B705" : "#7835D5"
        Accessible.role: Accessible.Button
        Accessible.name: texto
        Accessible.onPressAction: acionado()

        Text {
            anchors.centerIn: parent
            text: botao.texto
            color: botao.ativo ? "#211933" : "white"
            font.pixelSize: 16
        }
        TapHandler {
            onTapped: botao.acionado()
        }
    }

    component Rotulo: Text {
        color: "white"
        font.pixelSize: 16
        width: 180
        height: 44
        verticalAlignment: Text.AlignVCenter
    }

    component Secao: Text {
        color: "#F2B705"
        font.pixelSize: 18
        font.bold: true
        topPadding: 12
    }

    Column {
        anchors.fill: parent
        anchors.margins: 24
        spacing: 8

        Text {
            text: "Veículo virtual · estado real"
            color: "white"
            font.pixelSize: 24
        }
        Text {
            text: janela.textoConexao()
            color: "white"
            opacity: 0.6
            font.pixelSize: 16
        }

        // Sem conexão não há estado: os controles somem em vez de mostrar valores falsos.
        Column {
            visible: Simulador.conexao === Simulador.Conectado
            spacing: 8

            Secao { text: "Portas" }
            Repeater {
                model: Simulador.portas
                Row {
                    required property var modelData
                    readonly property bool aberta: modelData.aberta === "open"
                    spacing: 12
                    Rotulo { text: janela.nomes[modelData.id] || modelData.id }
                    Rotulo {
                        text: (aberta ? "Aberta" : "Fechada") + " · "
                              + (modelData.trava === "locked" ? "travada" : "destravada")
                    }
                    Botao {
                        texto: aberta ? "Fechar" : "Abrir"
                        onAcionado: Simulador.abrirPorta(modelData.id, !aberta)
                    }
                }
            }

            Secao { text: "Falhas" }
            Row {
                spacing: 12
                Rotulo { text: "Fonte de leitura"; width: 130 }
                Botao {
                    texto: Simulador.disponivel ? "Disponível" : "Indisponível"
                    ativo: !Simulador.disponivel
                    onAcionado: Simulador.definirDisponivel(!Simulador.disponivel)
                }
                Rotulo { text: "Condição segura"; width: 130 }
                Botao {
                    texto: Simulador.condicaoSegura ? "Confirmada" : "Não confirmada"
                    ativo: !Simulador.condicaoSegura
                    onAcionado: Simulador.definirCondicaoSegura(!Simulador.condicaoSegura)
                }
            }

            Secao { text: "Velocidade: " + Simulador.velocidade.toFixed(0) + " km/h (trava a 20)" }
            Row {
                spacing: 8
                Repeater {
                    model: [0, 10, 19, 20, 30, 60]
                    Botao {
                        required property int modelData
                        width: 88
                        texto: modelData + " km/h"
                        ativo: Simulador.velocidade === modelData
                        onAcionado: Simulador.definirVelocidade(modelData)
                    }
                }
            }

            Secao { text: "Chave" }
            Row {
                spacing: 12
                Botao { texto: "Travar"; onAcionado: Simulador.chaveTravar() }
                Botao { texto: "Destravar"; onAcionado: Simulador.chaveDestravar() }
                Rotulo { text: "Só o motorista"; width: 136 }
                Botao {
                    texto: Simulador.soMotorista ? "Ligado" : "Desligado"
                    ativo: Simulador.soMotorista
                    onAcionado: Simulador.definirSoMotorista(!Simulador.soMotorista)
                }
            }

            Text {
                width: janela.width - 48
                text: Simulador.erro ? "Recusado pelo Core: " + Simulador.erro : " "
                color: "#FF8A80"
                wrapMode: Text.Wrap
                font.pixelSize: 16
            }
        }
    }
}
