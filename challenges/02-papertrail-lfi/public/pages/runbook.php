<h2>Analyst runbook / rev. 02</h2>
<p>The portal records basic request metadata to support incident triage. Every request produces an entry in the local request log.</p>
<h3>Diagnostic checklist</h3>
<ol><li>Verify report template selection.</li><li>Check that file-based documents render correctly.</li><li>Inspect the application's request log when debugging bad input.</li><li>Escalate suspicious server-side behavior to security engineering.</li></ol>
<div class="notice"><strong>DEV NOTE</strong><p>The runtime directory is not part of the public web root. Reports should only render approved content.</p></div>
