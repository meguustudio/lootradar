#include "giveawaymodel.h"
#include <QNetworkRequest>
#include <QUrl>
#include <QJsonDocument>
#include <QJsonObject>
#include <QJsonArray>
#include <QDebug>

GiveawayModel::GiveawayModel(QObject *parent)
    : QAbstractListModel(parent),
      m_networkManager(new QNetworkAccessManager(this)),
      m_reply(nullptr),
      m_isLoading(false)
{
}

GiveawayModel::~GiveawayModel()
{
    if (m_reply) {
        m_reply->deleteLater();
    }
}

int GiveawayModel::rowCount(const QModelIndex &parent) const
{
    if (parent.isValid())
        return 0;

    return m_currentFilter.isEmpty() ? m_giveaways.size() : m_filteredGiveaways.size();
}

QVariant GiveawayModel::data(const QModelIndex &index, int role) const
{
    if (!index.isValid() || index.row() < 0)
        return QVariant();

    const QList<Giveaway> &dataList = m_currentFilter.isEmpty() ? m_giveaways : m_filteredGiveaways;

    if (index.row() >= dataList.size())
        return QVariant();

    const Giveaway &giveaway = dataList.at(index.row());

    switch (role) {
    case IdRole:
        return giveaway.id;
    case TitleRole:
        return giveaway.title;
    case ThumbnailRole:
        return giveaway.thumbnail;
    case OpenGiveawayUrlRole:
        return giveaway.open_giveaway_url;
    case EndDateRole:
        return giveaway.end_date;
    case PlatformsRole:
        return giveaway.platforms;
    default:
        return QVariant();
    }
}

QHash<int, QByteArray> GiveawayModel::roleNames() const
{
    QHash<int, QByteArray> roles;
    roles[IdRole] = "id";
    roles[TitleRole] = "title";
    roles[ThumbnailRole] = "thumbnail";
    roles[OpenGiveawayUrlRole] = "open_giveaway_url";
    roles[EndDateRole] = "end_date";
    roles[PlatformsRole] = "platforms";
    return roles;
}

void GiveawayModel::fetchGiveaways()
{
    if (m_isLoading)
        return;

    m_isLoading = true;
    emit loadingChanged();

    QUrl url("https://www.gamerpower.com/api/giveaways");
    QNetworkRequest request(url);
    request.setHeader(QNetworkRequest::UserAgentHeader, "LootRadar/1.0");

    m_reply = m_networkManager->get(request);

    connect(m_reply, &QNetworkReply::finished, this, &GiveawayModel::onReplyFinished);
    connect(m_reply, QOverload<QNetworkReply::NetworkError>::of(&QNetworkReply::error),
            this, &GiveawayModel::onNetworkError);
}

void GiveawayModel::filterByPlatform(const QString &platform)
{
    m_currentFilter = platform;

    m_filteredGiveaways.clear();

    for (const Giveaway &giveaway : m_giveaways) {
        if (giveaway.platforms.contains(platform, Qt::CaseInsensitive)) {
            m_filteredGiveaways.append(giveaway);
        }
    }

    beginResetModel();
    endResetModel();
}

void GiveawayModel::clearFilter()
{
    m_currentFilter.clear();
    m_filteredGiveaways.clear();

    beginResetModel();
    endResetModel();
}

void GiveawayModel::onReplyFinished()
{
    if (!m_reply)
        return;

    if (m_reply->error() == QNetworkReply::NoError) {
        QByteArray responseData = m_reply->readAll();

        QJsonDocument jsonDoc = QJsonDocument::fromJson(responseData);
        if (jsonDoc.isArray()) {
            parseGiveaways(jsonDoc.array());
        }
    } else {
        emit errorOccurred(m_reply->errorString());
    }

    m_reply->deleteLater();
    m_reply = nullptr;

    m_isLoading = false;
    emit loadingChanged();
}

void GiveawayModel::onNetworkError(QNetworkReply::NetworkError error)
{
    Q_UNUSED(error);
    if (m_reply) {
        emit errorOccurred(m_reply->errorString());
    }
}

void GiveawayModel::parseGiveaways(const QJsonArray &jsonArray)
{
    beginResetModel();
    m_giveaways.clear();
    m_filteredGiveaways.clear();
    m_currentFilter.clear();

    for (const QJsonValue &value : jsonArray) {
        if (value.isObject()) {
            QJsonObject obj = value.toObject();

            Giveaway giveaway;
            giveaway.id = obj.value("id").toInt();
            giveaway.title = obj.value("title").toString();
            giveaway.thumbnail = obj.value("thumbnail").toString();
            giveaway.open_giveaway_url = obj.value("open_giveaway_url").toString();
            giveaway.end_date = obj.value("end_date").toString();
            giveaway.platforms = obj.value("platforms").toString();

            m_giveaways.append(giveaway);
        }
    }

    endResetModel();
}
