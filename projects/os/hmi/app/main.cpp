#include "coreclient.h"

#include <QDBusConnection>
#include <QGuiApplication>
#include <QQmlApplicationEngine>

int main(int argc, char *argv[])
{
    QGuiApplication app(argc, argv);
    CoreClient core(QDBusConnection::sessionBus());
    qmlRegisterSingletonInstance("Cronos", 1, 0, "Core", &core);
    QQmlApplicationEngine engine;
    engine.load(QUrl(QStringLiteral("qrc:/Main.qml")));
    if (engine.rootObjects().isEmpty())
        return 1;
    return app.exec();
}
