<?php
/* INTENTIONALLY VULNERABLE CTF. Never deploy beside real services. */
$accessLog = dirname(__DIR__) . '/runtime/access.log';
$ua = substr((string) ($_SERVER['HTTP_USER_AGENT'] ?? 'unknown'), 0, 480);
$ua = str_replace(["\n", "\r"], '', $ua);
@file_put_contents($accessLog, date('c') . ' | GET ' . ($_SERVER['REQUEST_URI'] ?? '/') . ' | ' . $ua . "\n", FILE_APPEND | LOCK_EX);

$page = (string) ($_GET['page'] ?? 'overview.php');
// The developer blocked remote URLs, but forgot directory traversal.
if (str_contains($page, '://') || str_starts_with($page, '/')) {
    http_response_code(403);
    $page = 'blocked.php';
}
$path = __DIR__ . '/pages/' . $page;
?>
<!DOCTYPE html><html lang="id"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>PAPERTRAIL / Incident Viewer</title><link rel="stylesheet" href="/assets/style.css"></head>
<body>
<header><div class="brand"><span class="mark">◇</span> PAPERTRAIL <span class="slim">/ IR CONSOLE</span></div><div class="status">SYSTEM ONLINE <span class="dot"></span></div></header>
<main><div class="rail"><p class="rail-caption">WORKSPACE</p><a href="/?page=overview.php" class="nav">▣ &nbsp; Overview</a><a href="/?page=runbook.php" class="nav">▤ &nbsp; Analyst runbook</a><p class="rail-caption second">DATA SOURCES</p><div class="nav disabled">◷ &nbsp; Archived reports</div><div class="rail-bottom">PAPERTRAIL v2.4<br>© SecFika Labs</div></div>
<div class="content"><div class="breadcrumb">OPERATIONS <span> / </span> INCIDENT VIEWER <span> / </span> DOCUMENTS</div><h1>Investigation notes<span class="accent">.</span></h1><p class="subtitle">Internal incident response documentation. Select a note from the workspace.</p>
<div class="pane"><div class="pane-head"><span>DOCUMENT PREVIEW</span><span class="dim">renderer: PHP / legacy mode</span></div><div class="pane-body">
<?php
if (is_file($path)) {
    // INTENDED VULNERABILITY: untrusted page path included as executable PHP.
    include $path;
} else {
    http_response_code(404);
    echo '<h2>Document not found</h2><p>Requested document could not be loaded. Try a different relative path.</p>';
}
?>
</div></div><div class="foot">CONFIDENTIAL · INTERNAL DOCUMENT WORKFLOW</div></div>
</main></body></html>
