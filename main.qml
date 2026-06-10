import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import LootRadar

ApplicationWindow {
    id: window
    visible: true
    width: 1400
    height: 900
    title: "LootRadar"

    color: "#ffffff"

    GiveawayModel {
        id: giveawayModel
    }

    RowLayout {
        anchors.fill: parent
        anchors.margins: 0
        spacing: 0

        // Left Sidebar
        Rectangle {
            Layout.preferredWidth: 200
            Layout.fillHeight: true
            color: "#2c3e50"

            ColumnLayout {
                anchors.fill: parent
                anchors.margins: 20
                anchors.topMargin: 30
                spacing: 20

                Text {
                    text: "LOOT RADAR"
                    font.pixelSize: 16
                    font.bold: true
                    color: "#ecf0f1"
                    Layout.alignment: Qt.AlignHCenter
                }

                Button {
                    text: "Refresh"
                    Layout.fillWidth: true
                    onClicked: giveawayModel.fetchGiveaways()
                }

                Rectangle {
                    Layout.fillWidth: true
                    height: 1
                    color: "#34495e"
                }

                Text {
                    text: "PLATFORMS"
                    font.pixelSize: 12
                    font.bold: true
                    color: "#95a5a6"
                }

                CheckBox {
                    id: steamCheck
                    text: "Steam"
                    Layout.fillWidth: true
                    palette.text: "#ecf0f1"
                    onCheckedChanged: applyPlatformFilters()
                }

                CheckBox {
                    id: epicCheck
                    text: "Epic Games"
                    Layout.fillWidth: true
                    palette.text: "#ecf0f1"
                    onCheckedChanged: applyPlatformFilters()
                }

                CheckBox {
                    id: gogCheck
                    text: "GOG"
                    Layout.fillWidth: true
                    palette.text: "#ecf0f1"
                    onCheckedChanged: applyPlatformFilters()
                }

                CheckBox {
                    id: ubisoftCheck
                    text: "Ubisoft Connect"
                    Layout.fillWidth: true
                    palette.text: "#ecf0f1"
                    onCheckedChanged: applyPlatformFilters()
                }

                Rectangle {
                    Layout.fillWidth: true
                    height: 1
                    color: "#34495e"
                }

                Button {
                    text: "Clear Filters"
                    Layout.fillWidth: true
                    onClicked: {
                        steamCheck.checked = false
                        epicCheck.checked = false
                        gogCheck.checked = false
                        ubisoftCheck.checked = false
                        giveawayModel.clearFilter()
                    }
                }

                Item { Layout.fillHeight: true }

                Text {
                    text: "Total: " + giveawayModel.rowCount()
                    font.pixelSize: 11
                    color: "#95a5a6"
                    Layout.alignment: Qt.AlignHCenter
                }
            }
        }

        // Main Content Area
        Rectangle {
            Layout.fillWidth: true
            Layout.fillHeight: true
            color: "#ecf0f1"

            ColumnLayout {
                anchors.fill: parent
                anchors.margins: 0
                spacing: 0

                // Header
                Rectangle {
                    Layout.fillWidth: true
                    Layout.preferredHeight: 60
                    color: "#34495e"

                    RowLayout {
                        anchors.fill: parent
                        anchors.leftMargin: 20
                        anchors.rightMargin: 20
                        spacing: 15

                        Text {
                            text: "Available Giveaways"
                            font.pixelSize: 18
                            font.bold: true
                            color: "#ecf0f1"
                        }

                        Item { Layout.fillWidth: true }

                        BusyIndicator {
                            visible: giveawayModel.loadingChanged
                            palette.highlight: "#3498db"
                        }

                        Text {
                            text: "Loading..."
                            font.pixelSize: 12
                            color: "#95a5a6"
                            visible: giveawayModel.loadingChanged
                        }
                    }
                }

                // GridView
                GridView {
                    id: gridView
                    Layout.fillWidth: true
                    Layout.fillHeight: true
                    Layout.margins: 20
                    model: giveawayModel
                    cellWidth: 280
                    cellHeight: 380
                    spacing: 20
                    clip: true

                    delegate: Rectangle {
                        width: gridView.cellWidth - 5
                        height: gridView.cellHeight - 5
                        radius: 8
                        color: "#ffffff"
                        border.color: "#bdc3c7"
                        border.width: 1

                        ColumnLayout {
                            anchors.fill: parent
                            anchors.margins: 0
                            spacing: 0

                            // Thumbnail Image
                            Image {
                                source: model.thumbnail
                                Layout.fillWidth: true
                                Layout.preferredHeight: 200
                                fillMode: Image.PreserveAspectCrop
                                asynchronous: true

                                Rectangle {
                                    anchors.fill: parent
                                    color: "#95a5a6"
                                    visible: parent.status === Image.Loading
                                    opacity: 0.5
                                }
                            }

                            // Card Content
                            ColumnLayout {
                                Layout.fillWidth: true
                                Layout.fillHeight: true
                                Layout.margins: 15
                                spacing: 10

                                // Title
                                Text {
                                    text: model.title
                                    font.pixelSize: 14
                                    font.bold: true
                                    color: "#2c3e50"
                                    wrapMode: Text.WordWrap
                                    elide: Text.ElideRight
                                    maximumLineCount: 2
                                    Layout.fillWidth: true
                                }

                                // Spacer
                                Item { Layout.fillHeight: true }

                                // End Date
                                Rectangle {
                                    Layout.fillWidth: true
                                    Layout.preferredHeight: 40
                                    color: "#ecf0f1"
                                    radius: 4

                                    ColumnLayout {
                                        anchors.fill: parent
                                        anchors.margins: 8
                                        spacing: 2

                                        Text {
                                            text: "Ends:"
                                            font.pixelSize: 10
                                            color: "#7f8c8d"
                                            font.bold: true
                                        }

                                        Text {
                                            text: model.end_date
                                            font.pixelSize: 11
                                            color: "#2c3e50"
                                            wrapMode: Text.WordWrap
                                            elide: Text.ElideRight
                                            maximumLineCount: 2
                                        }
                                    }
                                }

                                // Platforms
                                Text {
                                    text: "Platforms: " + model.platforms
                                    font.pixelSize: 10
                                    color: "#7f8c8d"
                                    wrapMode: Text.WordWrap
                                    elide: Text.ElideRight
                                    maximumLineCount: 2
                                    Layout.fillWidth: true
                                }

                                // Claim Now Button
                                Button {
                                    text: "Claim Now →"
                                    Layout.fillWidth: true
                                    Layout.preferredHeight: 40
                                    palette.button: "#3498db"
                                    palette.buttonText: "#ffffff"

                                    onClicked: {
                                        Qt.openUrlExternally(model.open_giveaway_url)
                                    }

                                    contentItem: Text {
                                        text: parent.text
                                        font.bold: true
                                        color: "#ffffff"
                                        horizontalAlignment: Text.AlignHCenter
                                        verticalAlignment: Text.AlignVCenter
                                    }

                                    background: Rectangle {
                                        color: parent.hovered ? "#2980b9" : "#3498db"
                                        radius: 4
                                        Behavior on color { ColorAnimation { duration: 150 } }
                                    }
                                }
                            }
                        }
                    }

                    ScrollBar.vertical: ScrollBar {
                        active: true
                        palette.mid: "#3498db"
                    }
                }
            }
        }
    }

    function applyPlatformFilters() {
        var selectedPlatforms = []

        if (steamCheck.checked) selectedPlatforms.push("Steam")
        if (epicCheck.checked) selectedPlatforms.push("Epic Games")
        if (gogCheck.checked) selectedPlatforms.push("GOG")
        if (ubisoftCheck.checked) selectedPlatforms.push("Ubisoft Connect")

        if (selectedPlatforms.length === 0) {
            giveawayModel.clearFilter()
        } else if (selectedPlatforms.length === 1) {
            giveawayModel.filterByPlatform(selectedPlatforms[0])
        } else {
            // For multiple filters, we need to apply OR logic
            // This requires filtering on the QML side or modifying the C++ model
            // For now, apply the first selected platform
            giveawayModel.filterByPlatform(selectedPlatforms[0])
        }
    }

    Component.onCompleted: {
        giveawayModel.fetchGiveaways()
    }
}
