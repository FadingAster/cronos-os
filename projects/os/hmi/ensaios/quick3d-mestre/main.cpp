// Ensaio do mestre do Cronos no Qt Quick 3D.
// Carrega cena.qml, salva uma captura por pose e mede o intervalo entre quadros
// com o carro girando. Uso: cronos-q3d <cena.qml> <pasta-de-saida> [pose1,pose2,...]
#include <QDir>
#include <QElapsedTimer>
#include <QFile>
#include <QGuiApplication>
#include <QJsonArray>
#include <QJsonDocument>
#include <QJsonObject>
#include <QQuickItem>
#include <QQuickView>
#include <QSGRendererInterface>
#include <QSurfaceFormat>
#include <QTimer>
#include <algorithm>

static double rssMiB()
{
    QFile f("/proc/self/status");
    if (!f.open(QIODevice::ReadOnly))
        return -1;
    for (const QByteArray &linha : f.readAll().split('\n'))
        if (linha.startsWith("VmRSS:"))
            return linha.simplified().split(' ').value(1).toDouble() / 1024.0;
    return -1;
}

int main(int argc, char **argv)
{
    QSurfaceFormat formato = QSurfaceFormat::defaultFormat();
    formato.setSwapInterval(0); // sem vsync, para o intervalo refletir o custo do quadro
    QSurfaceFormat::setDefaultFormat(formato);

    QGuiApplication app(argc, argv);
    const QStringList args = app.arguments();
    if (args.size() < 3) {
        qCritical("uso: cronos-q3d <cena.qml> <pasta-de-saida> [pose1,pose2,...]");
        return 2;
    }
    const QString saida = args.at(2);
    QDir().mkpath(saida);

    QJsonObject rel;
    rel["rss_inicial_mib"] = rssMiB();
    QQuickView view;
    view.setResizeMode(QQuickView::SizeRootObjectToView);
    view.resize(1280, 720);
    QElapsedTimer carga;
    carga.start();
    view.setSource(QUrl::fromLocalFile(args.at(1)));
    if (view.status() != QQuickView::Ready) {
        for (const auto &e : view.errors())
            qCritical("%s", qPrintable(e.toString()));
        return 1;
    }
    rel["setSource_ms"] = double(carga.elapsed());
    view.show();

    int quadros = 0;
    bool medindo = false;
    QElapsedTimer relogio;
    qint64 anterior = 0;
    QList<double> intervalosMs;
    QObject::connect(&view, &QQuickWindow::frameSwapped, [&] {
        if (++quadros == 1)
            rel["primeiro_quadro_ms"] = double(carga.elapsed());
        if (medindo) {
            const qint64 agora = relogio.nsecsElapsed();
            if (anterior)
                intervalosMs << (agora - anterior) / 1e6;
            anterior = agora;
        }
    });

    QQuickItem *raiz = view.rootObject();
    // Terceiro argumento opcional: poses separadas por vírgula, no lugar das da cena.
    const QStringList poses = args.size() > 3 ? args.at(3).split(',')
                                              : raiz->property("poses").toStringList();
    int indice = 0;
    QTimer passo;
    passo.setInterval(1500);
    QObject::connect(&passo, &QTimer::timeout, [&] {
        // O backend de software do Qt Quick não desenha cenas 3D: as capturas sairiam vazias.
        if (view.rendererInterface()->graphicsApi() == QSGRendererInterface::Software) {
            qCritical("backend de software ativo: o Qt Quick 3D exige OpenGL, Vulkan ou outra API de GPU");
            app.exit(3);
            return;
        }
        if (indice < poses.size()) {
            // A pose anterior já teve tempo de renderizar: captura e avança.
            if (indice > 0 || raiz->property("pose").toString() == poses.first()) {
                const QString nome = raiz->property("pose").toString();
                view.grabWindow().save(saida + "/" + nome + ".png");
            }
            ++indice;
            if (indice < poses.size()) {
                raiz->setProperty("pose", poses.at(indice));
                return;
            }
            rel["rss_apos_capturas_mib"] = rssMiB();
            raiz->setProperty("pose", "giro");
            raiz->setProperty("girar", true);
            medindo = true;
            relogio.start();
            passo.setInterval(5000);
            return;
        }
        medindo = false;
        passo.stop();
        std::sort(intervalosMs.begin(), intervalosMs.end());
        auto pct = [&](double p) {
            return intervalosMs.isEmpty() ? -1.0 : intervalosMs.at(int(p * (intervalosMs.size() - 1)));
        };
        double soma = 0;
        for (double v : intervalosMs)
            soma += v;
        QJsonObject giro;
        giro["quadros"] = intervalosMs.size();
        giro["media_ms"] = intervalosMs.isEmpty() ? -1 : soma / intervalosMs.size();
        giro["mediana_ms"] = pct(0.5);
        giro["p95_ms"] = pct(0.95);
        giro["max_ms"] = intervalosMs.isEmpty() ? -1 : intervalosMs.last();
        rel["giro_5s"] = giro;
        rel["rss_final_mib"] = rssMiB();
        rel["janela"] = QJsonArray{view.width(), view.height()};
        rel["api_grafica"] = int(view.rendererInterface()->graphicsApi());
        QFile f(saida + "/medicoes.json");
        f.open(QIODevice::WriteOnly);
        f.write(QJsonDocument(rel).toJson());
        printf("%s", QJsonDocument(rel).toJson().constData());
        app.quit();
    });
    raiz->setProperty("pose", poses.first());
    passo.start();
    return app.exec();
}
