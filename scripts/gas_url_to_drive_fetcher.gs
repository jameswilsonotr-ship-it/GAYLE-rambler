/**
 * GAYLE-rambler :: Google Apps Script URL-to-Drive Downloader & Auto-Unzipper
 * Deploy as Web App (Execute as: Me, Access: Anyone with link or Only myself).
 * Call via GET:  ?url=<encoded_github_release_url>&folderId=<drive_folder_id>&unzip=true
 */
function doGet(e) {
  var url = e && e.parameter && e.parameter.url;
  var folderId = (e && e.parameter && e.parameter.folderId) || "";
  var shouldUnzip = (e && e.parameter && e.parameter.unzip === "true");
  if (!url) {
    return ContentService.createTextOutput(JSON.stringify({
      ok: false,
      error: "Missing ?url= parameter",
      example: "?url=https://github.com/jameswilsonotr-ship-it/GAYLE-rambler-burble/releases/latest/download/GAYLE-rambler-burble-latest.apk&folderId=YOUR_FOLDER_ID"
    })).setMimeType(ContentService.MimeType.JSON);
  }
  var resp = UrlFetchApp.fetch(url, { followRedirects: true, muteHttpExceptions: true });
  var code = resp.getResponseCode();
  if (code < 200 || code >= 300) {
    return ContentService.createTextOutput(JSON.stringify({ ok: false, http_status: code, url: url }))
      .setMimeType(ContentService.MimeType.JSON);
  }
  var blob = resp.getBlob();
  var filename = url.split("/").pop().split("?")[0] || "downloaded_file.bin";
  blob.setName(filename);
  var targetFolder = folderId ? DriveApp.getFolderById(folderId) : DriveApp.getRootFolder();
  var created = [];
  if (shouldUnzip && filename.toLowerCase().endsWith(".zip")) {
    var unzipped = Utilities.unzip(blob);
    for (var i = 0; i < unzipped.length; i++) {
      var f = targetFolder.createFile(unzipped[i]);
      created.push({ name: f.getName(), id: f.getId(), url: f.getUrl(), size: f.getSize() });
    }
  } else {
    var file = targetFolder.createFile(blob);
    created.push({ name: file.getName(), id: file.getId(), url: file.getUrl(), size: file.getSize() });
  }
  return ContentService.createTextOutput(JSON.stringify({
    ok: true,
    source_url: url,
    unzipped: shouldUnzip,
    files: created
  })).setMimeType(ContentService.MimeType.JSON);
}
