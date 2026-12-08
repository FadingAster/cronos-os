// Cena de ensaio do mestre do Cronos no Qt Quick 3D. Não é a Home aprovada:
// o piso e a luz servem só para conferir forma, materiais e pivôs.
// Unidades do GLB: metros, +Y para cima, frente do carro em -Z, lado E em -X.
import QtQuick
import QtQuick3D
import QtQuick3D.Helpers
import "gerado"

Rectangle {
    id: raiz
    color: "#F8F7FC"

    // Poses capturadas pelo programa de ensaio, nesta ordem.
    property var poses: ["dianteira-34", "dianteira-34-sem-sombra", "dianteira-34-sem-ambiente",
                         "traseira-34", "perfil", "inferior-esterco"]
    property string pose: "dianteira-34"
    property bool girar: false
    // Diagnóstico das manchas nas portas: sem sombra, e sem sombra nem céu procedural.
    readonly property bool semSombra: pose === "dianteira-34-sem-sombra" || pose === "dianteira-34-sem-ambiente"
    readonly property bool semAmbiente: pose === "dianteira-34-sem-ambiente"

    readonly property var camera: ({
        "dianteira-34":              { yaw: -135, pitch: -12, dist: 11.5 },
        "dianteira-34-sem-sombra":   { yaw: -135, pitch: -12, dist: 11.5 },
        "dianteira-34-sem-ambiente": { yaw: -135, pitch: -12, dist: 11.5 },
        "traseira-34":             { yaw: 45,   pitch: -12, dist: 11.5 },
        "perfil":                  { yaw: -90,  pitch: -2,  dist: 12.5 },
        // De baixo, sem o piso: as rodas dianteiras esterçadas mostram onde fica o pivô.
        "inferior-esterco":        { yaw: 0,    pitch: 90,  dist: 13.0 },
        "giro":                    { yaw: -135, pitch: -12, dist: 11.5 }
    })
    readonly property var cam: camera[pose]
    readonly property real esterco: pose === "inferior-esterco" ? 25 : 0

    View3D {
        anchors.fill: parent
        environment: SceneEnvironment {
            backgroundMode: SceneEnvironment.Color
            clearColor: "#F8F7FC"
            antialiasingMode: SceneEnvironment.MSAA
            antialiasingQuality: SceneEnvironment.High
            tonemapMode: SceneEnvironment.TonemapModeFilmic
            lightProbe: raiz.semAmbiente ? null : ceu
            probeExposure: 0.9
        }
        Texture { id: ceu; textureData: ProceduralSkyTextureData {} }

        Node {
            id: orbitaYaw
            y: 0.65
            eulerRotation.y: raiz.cam.yaw
            NumberAnimation on eulerRotation.y {
                running: raiz.girar
                from: -135; to: 225; duration: 5000; loops: Animation.Infinite
            }
            Node {
                eulerRotation.x: raiz.cam.pitch
                PerspectiveCamera {
                    z: raiz.cam.dist
                    fieldOfView: 30
                    clipNear: 0.1   // o padrão (10) supõe centímetros e cortaria o carro
                    clipFar: 100
                }
            }
        }

        DirectionalLight {
            eulerRotation: Qt.vector3d(-55, -30, 0)
            brightness: 1.2
            castsShadow: !raiz.semSombra
            shadowMapQuality: Light.ShadowMapQualityHigh
            shadowFactor: 60
        }

        // Piso de teste para receber a sombra (disco de 5,6 m, 2 cm de espessura).
        Model {
            source: "#Cylinder"
            visible: raiz.pose !== "inferior-esterco"
            y: -0.01
            scale: Qt.vector3d(0.056, 0.0002, 0.056)
            materials: PrincipledMaterial { baseColor: "#E7E1F2"; roughness: 0.8 }
        }

        Cronos_2024_agl {
            rodaDianteiraD.eulerRotation.y: raiz.esterco
            rodaDianteiraE.eulerRotation.y: raiz.esterco
        }
    }

    Text {
        anchors { left: parent.left; bottom: parent.bottom; margins: 12 }
        text: "Ensaio Qt Quick 3D · mestre v5 r38 · " + raiz.pose
        color: "#211933"; font.pixelSize: 14
    }
}
