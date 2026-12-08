// Espaço de cor de PrincipledMaterial.baseColor no Qt Quick 3D desta instalação.
// O balsam grava baseColorFactor do glTF (linear) como hex. Amostras, da esquerda para a direita:
//   A: Rectangle 2D "#c4c0b6" (referência sRGB do Qt Quick)
//   B: plano 3D sem luz e sem tonemap, baseColor "#c4c0b6" (o que o balsam gerou)
//   C: plano 3D sem luz e sem tonemap, baseColor "#e3e1dc" (o mesmo fator convertido de linear para sRGB)
// Se B sair igual a A, o hex é lido como sRGB e a pintura do GLB escurece na conversão.
import QtQuick
import QtQuick3D

Rectangle {
    id: raiz
    color: "#000000"
    property var poses: ["cor-sem-tonemap", "cor-tonemap-linear"]
    property string pose: "cor-sem-tonemap"
    property bool girar: false

    Rectangle { x: 40; y: 260; width: 360; height: 200; color: "#c4c0b6" }

    View3D {
        x: 440; y: 0; width: 840; height: 720
        environment: SceneEnvironment {
            backgroundMode: SceneEnvironment.Color
            clearColor: "#000000"
            tonemapMode: raiz.pose === "cor-tonemap-linear" ? SceneEnvironment.TonemapModeLinear : SceneEnvironment.TonemapModeNone
            antialiasingMode: SceneEnvironment.NoAA
        }
        OrthographicCamera { z: 600; clipNear: 1; clipFar: 2000 }
        Model {
            source: "#Rectangle"; x: -210; scale: Qt.vector3d(3.6, 2, 1)
            materials: PrincipledMaterial { lighting: PrincipledMaterial.NoLighting; baseColor: "#c4c0b6" }
        }
        Model {
            source: "#Rectangle"; x: 210; scale: Qt.vector3d(3.6, 2, 1)
            materials: PrincipledMaterial { lighting: PrincipledMaterial.NoLighting; baseColor: "#e3e1dc" }
        }
    }
}
