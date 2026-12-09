import QtQuick
import QtQuick.Controls.Material
import CronosDev

// Painel de desenvolvimento (OS-006 e OS-007): altera o veículo virtual e injeta falhas pelo
// org.cronos.Simulator1. Mostra o estado real do simulador; a HMI mostra o que ela lê.
// Os controles exibem só o estado lido: o clique pede a mudança, e a leitura seguinte a mostra.
ApplicationWindow {
    id: janela
    width: 680
    height: 760
    visible: true
    title: "Cronos OS · painel de desenvolvimento"
    Material.theme: Material.Dark
    Material.background: "#211933"
    Material.accent: "#F2B705"
    Material.primary: "#7835D5"

    readonly property var nomes: ({
        "door.front_left": "Dianteira esquerda",
        "door.front_right": "Dianteira direita",
        "door.rear_left": "Traseira esquerda",
        "door.rear_right": "Traseira direita",
        "window.front_left": "Dianteiro esquerdo",
        "window.front_right": "Dianteiro direito",
        "window.rear_left": "Traseiro esquerdo",
        "window.rear_right": "Traseiro direito",
        "trunk": "Porta-malas"
    })

    function textoConexao() {
        switch (Simulador.conexao) {
        case Simulador.Conectado: return "Conectado ao veículo virtual"
        case Simulador.SemVeiculo: return "Core sem --veiculo-virtual"
        case Simulador.SemConexao: return "Sem conexão com o Core"
        default: return "Aguardando o Core"
        }
    }

    // Interruptor que não muda sozinho: pede a mudança e espera a leitura.
    component Opcao: Switch {
        property bool ligado
        signal pedir(bool ligar)
        checkable: false
        checked: ligado
        onClicked: pedir(!ligado)
    }

    component Rotulo: Label {
        width: 180
        height: 48
        verticalAlignment: Text.AlignVCenter
        font.pixelSize: 16
    }

    component Secao: Label {
        color: Material.accent
        font.pixelSize: 18
        font.bold: true
        topPadding: 8
    }

    ScrollView {
        anchors.fill: parent
        contentWidth: availableWidth

        Column {
            x: 24
            y: 24
            width: janela.width - 48
            spacing: 4

            Label {
                text: "Veículo virtual · estado real"
                font.pixelSize: 24
            }
            Label {
                text: janela.textoConexao()
                opacity: 0.6
                font.pixelSize: 16
            }

            // Sem conexão não há estado: os controles somem em vez de mostrar valores falsos.
            Column {
                visible: Simulador.conexao === Simulador.Conectado
                spacing: 4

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
                        Button {
                            width: 140
                            text: aberta ? "Fechar" : "Abrir"
                            onClicked: Simulador.abrirPorta(modelData.id, !aberta)
                        }
                    }
                }

                // Abrir e fechar aqui é o botão físico do vidro ou a mão na tampa, sem as
                // regras do comando do Cronos OS.
                Secao { text: "Vidros e porta-malas" }
                Repeater {
                    model: Simulador.pecas
                    Row {
                        required property var modelData
                        readonly property bool aberta: modelData.aberta === "open"
                        spacing: 12
                        Rotulo { text: janela.nomes[modelData.id] || modelData.id }
                        Rotulo {
                            width: 110
                            text: aberta ? "Aberto" : "Fechado"
                        }
                        Button {
                            width: 120
                            text: aberta ? "Fechar" : "Abrir"
                            onClicked: Simulador.abrirPeca(modelData.id, !aberta)
                        }
                        Opcao {
                            visible: modelData.id !== "trunk"
                            text: "Obstáculo"
                            ligado: modelData.obstaculo
                            onPedir: ligar => Simulador.definirObstaculo(modelData.id, ligar)
                        }
                    }
                }

                Secao { text: "Chave" }
                Opcao {
                    text: "Em MAR (vidros funcionam)"
                    ligado: Simulador.ignicao
                    onPedir: ligar => Simulador.definirIgnicao(ligar)
                }
                Row {
                    spacing: 12
                    Button { width: 120; text: "Travar"; onClicked: Simulador.chaveTravar() }
                    Button { width: 120; text: "Destravar"; onClicked: Simulador.chaveDestravar() }
                    Opcao {
                        text: "Destravar só o motorista"
                        ligado: Simulador.soMotorista
                        onPedir: ligar => Simulador.definirSoMotorista(ligar)
                    }
                }

                Secao { text: "Velocidade · trava ao passar de 20 km/h" }
                Row {
                    spacing: 12
                    Slider {
                        id: velocidade
                        width: 400
                        from: 0
                        to: 160
                        stepSize: 1
                        snapMode: Slider.SnapAlways
                        value: Simulador.velocidade
                        Accessible.name: "Velocidade"
                        onMoved: Simulador.definirVelocidade(value)
                    }
                    SpinBox {
                        from: 0
                        to: 160
                        value: Math.round(Simulador.velocidade)
                        Accessible.name: "Velocidade em km/h"
                        onValueModified: Simulador.definirVelocidade(value)
                    }
                }

                Secao { text: "Falhas" }
                Flow {
                    width: janela.width - 48
                    spacing: 12
                    Opcao {
                        text: "Fonte de leitura disponível"
                        ligado: Simulador.disponivel
                        onPedir: ligar => Simulador.definirDisponivel(ligar)
                    }
                    Opcao {
                        text: "Condição segura"
                        ligado: Simulador.condicaoSegura
                        onPedir: ligar => Simulador.definirCondicaoSegura(ligar)
                    }
                    Opcao {
                        text: "Posição dos vidros informada"
                        ligado: Simulador.posicaoVidros
                        onPedir: ligar => Simulador.definirPosicaoVidros(ligar)
                    }
                }

                Label {
                    width: janela.width - 48
                    bottomPadding: 24
                    text: Simulador.erro ? "Recusado pelo Core: " + Simulador.erro : " "
                    color: "#FF8A80"
                    wrapMode: Text.Wrap
                    font.pixelSize: 16
                }
            }
        }
    }
}
