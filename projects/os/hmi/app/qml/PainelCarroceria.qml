import QtQuick
import Cronos

// Painel provisório dos vidros e do porta-malas (OS-007): estados, comandos e o ciclo do
// comando. Sem a posição informada pelo carro, o vidro fica só com os botões, e o resultado
// é "enviado", nunca "confirmado". Sem 3D, animações ou acabamento visual nesta entrega.
Item {
    id: painel

    readonly property bool simulacao: Carroceria.portaMalas.fonte === "simulator"
                                      || Carroceria.vidros.some(v => v.fonte === "simulator")
    readonly property bool podeComandar: Carroceria.conexao === Carroceria.Conectado
                                         && Carroceria.comando !== Carroceria.Pendente
    readonly property var nomes: ({
        "window.front_left": "Vidro dianteiro esquerdo",
        "window.front_right": "Vidro dianteiro direito",
        "window.rear_left": "Vidro traseiro esquerdo",
        "window.rear_right": "Vidro traseiro direito",
        "trunk": "Porta-malas"
    })
    readonly property var motivos: ({
        "unavailable": "fonte indisponível",
        "unsafe_condition": "condição segura não confirmada",
        "ignition_off": "chave fora de MAR",
        "vehicle_moving": "carro em movimento",
        "pinch_protection": "antiesmagamento: o vidro encontrou um obstáculo e voltou",
        "not_supported": "não suportado",
        "sem_conexao": "sem conexão com o Core",
        "sem_veiculo": "veículo virtual não ativo no Core"
    })

    function textoConexao() {
        switch (Carroceria.conexao) {
        case Carroceria.Conectado: return "Conectado ao Core"
        case Carroceria.SemVeiculo: return "Veículo virtual não ativo no Core"
        case Carroceria.SemConexao: return "Sem conexão com o Core"
        default: return "Aguardando o Core"
        }
    }

    function textoEstado(p, semLeitura) {
        if (p.status !== "available") return semLeitura
        return p.aberta === "open" ? "Aberto" : p.aberta === "closed" ? "Fechado" : "Estado desconhecido"
    }

    function textoComando() {
        const acao = (Carroceria.acao === "Open" ? "Abrir " : "Fechar ")
                     + (nomes[Carroceria.alvo] || Carroceria.alvo).toLowerCase()
        switch (Carroceria.comando) {
        case Carroceria.Pendente: return acao + ": aguardando o Core…"
        case Carroceria.Confirmado: return acao + ": confirmado pelo Core"
        case Carroceria.Enviado: return acao + ": enviado ao carro, sem confirmação (o carro não informa a posição do vidro)"
        case Carroceria.Rejeitado: return acao + ": rejeitado (" + (motivos[Carroceria.motivo] || Carroceria.motivo) + ")"
        case Carroceria.SemConfirmacao: return acao + ": sem confirmação do Core; acima, o estado lido agora"
        default: return " "
        }
    }

    Column {
        anchors.centerIn: parent
        width: 520
        spacing: 16

        Row {
            spacing: 16
            Text {
                text: "Vidros e porta-malas"
                color: "#211933"
                font.pixelSize: 28
            }
            Rectangle {
                visible: painel.simulacao
                width: selo.implicitWidth + 24
                height: 36
                radius: 8
                color: "#F2B705"
                Text {
                    id: selo
                    anchors.centerIn: parent
                    text: "SIMULAÇÃO"
                    color: "#211933"
                    font.pixelSize: 18
                    font.bold: true
                }
            }
        }

        Text {
            text: textoConexao()
            color: "#211933"
            opacity: Carroceria.conexao === Carroceria.Conectado ? 0.6 : 1
            font.pixelSize: 20
        }

        Grid {
            columns: 2
            spacing: 12

            Repeater {
                model: Carroceria.vidros
                Rectangle {
                    required property var modelData
                    width: 254
                    height: 140
                    radius: 12
                    color: "white"
                    border.width: 2
                    border.color: modelData.aberta === "open" ? "#7835D5" : "#DDD8EA"

                    Column {
                        anchors.fill: parent
                        anchors.margins: 14
                        spacing: 4
                        Text {
                            text: painel.nomes[modelData.id]
                            color: "#211933"
                            opacity: 0.6
                            font.pixelSize: 16
                        }
                        Text {
                            width: parent.width
                            text: painel.textoEstado(modelData, "Posição desconhecida")
                            color: "#211933"
                            font.pixelSize: 22
                            font.bold: true
                            fontSizeMode: Text.HorizontalFit
                            minimumPixelSize: 14
                        }
                        Item { width: 1; height: 4 }
                        // O mesmo controle com ou sem posição informada.
                        Row {
                            spacing: 8
                            Botao {
                                width: 109
                                height: 44
                                texto: "Abrir"
                                habilitado: painel.podeComandar
                                onAcionado: Carroceria.abrir(modelData.id)
                            }
                            Botao {
                                width: 109
                                height: 44
                                texto: "Fechar"
                                habilitado: painel.podeComandar
                                onAcionado: Carroceria.fechar(modelData.id)
                            }
                        }
                    }
                }
            }
        }

        Rectangle {
            width: 520
            height: 88
            radius: 12
            color: "white"
            border.width: 2
            border.color: Carroceria.portaMalas.aberta === "open" ? "#7835D5" : "#DDD8EA"

            Column {
                anchors.left: parent.left
                anchors.verticalCenter: parent.verticalCenter
                anchors.leftMargin: 14
                spacing: 4
                Text {
                    text: "Porta-malas"
                    color: "#211933"
                    opacity: 0.6
                    font.pixelSize: 16
                }
                Text {
                    text: painel.textoEstado(Carroceria.portaMalas, "Dado indisponível")
                    color: "#211933"
                    font.pixelSize: 22
                    font.bold: true
                }
            }
            // Só abrir: o pedido solta a fechadura; fechar é à mão.
            Botao {
                anchors.right: parent.right
                anchors.verticalCenter: parent.verticalCenter
                anchors.rightMargin: 14
                width: 160
                height: 44
                texto: "Abrir"
                habilitado: painel.podeComandar
                onAcionado: Carroceria.abrir("trunk")
            }
        }

        Text {
            width: parent.width
            text: textoComando()
            color: Carroceria.comando === Carroceria.Rejeitado || Carroceria.comando === Carroceria.SemConfirmacao
                   ? "#B3261E" : Carroceria.comando === Carroceria.Enviado ? "#8C5E00" : "#211933"
            wrapMode: Text.Wrap
            font.pixelSize: 18
        }
    }
}
