#ifndef GIVEAWAYMODEL_H
#define GIVEAWAYMODEL_H

#include <QAbstractListModel>
#include <QNetworkAccessManager>
#include <QNetworkReply>
#include <QJsonArray>
#include <QJsonObject>
#include <QList>

struct Giveaway {
    int id;
    QString title;
    QString thumbnail;
    QString open_giveaway_url;
    QString end_date;
    QString platforms;
};

class GiveawayModel : public QAbstractListModel {
    Q_OBJECT
    QML_ELEMENT

public:
    enum GiveawayRole {
        IdRole = Qt::UserRole + 1,
        TitleRole,
        ThumbnailRole,
        OpenGiveawayUrlRole,
        EndDateRole,
        PlatformsRole
    };
    Q_ENUM(GiveawayRole)

    explicit GiveawayModel(QObject *parent = nullptr);
    ~GiveawayModel();

    int rowCount(const QModelIndex &parent = QModelIndex()) const override;
    QVariant data(const QModelIndex &index, int role = Qt::DisplayRole) const override;
    QHash<int, QByteArray> roleNames() const override;

    Q_INVOKABLE void fetchGiveaways();
    Q_INVOKABLE void filterByPlatform(const QString &platform);
    Q_INVOKABLE void clearFilter();

signals:
    void loadingChanged();
    void errorOccurred(const QString &errorMessage);

private slots:
    void onReplyFinished();
    void onNetworkError(QNetworkReply::NetworkError error);

private:
    void parseGiveaways(const QJsonArray &jsonArray);

    QNetworkAccessManager *m_networkManager;
    QNetworkReply *m_reply;
    QList<Giveaway> m_giveaways;
    QList<Giveaway> m_filteredGiveaways;
    QString m_currentFilter;
    bool m_isLoading;
};

#endif // GIVEAWAYMODEL_H
