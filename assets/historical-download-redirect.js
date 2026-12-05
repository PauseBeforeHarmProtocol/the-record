(() => {
  "use strict";

  const projectPrefix = "/the-record/";
  const rawPath = decodeURIComponent(window.location.pathname);
  const artifactPath = rawPath.startsWith(projectPrefix)
    ? rawPath.slice(projectPrefix.length)
    : rawPath.replace(/^\/+/, "");
  if (!/^artifacts\/.+\.(?:zip|pdf)$/i.test(artifactPath)) return;

  const status = document.getElementById("legacy-download-status");
  const siteBase = window.location.hostname.endsWith("github.io") ? projectPrefix : "/";
  fetch(`${siteBase}data/pages_external_artifacts.json`, { cache: "no-store" })
    .then((response) => {
      if (!response.ok) throw new Error(`inventory request failed (${response.status})`);
      return response.json();
    })
    .then((inventory) => {
      const match = inventory.artifacts.find((item) => item.path === artifactPath);
      if (!match) return;
      if (status) {
        status.textContent = "This historical download is preserved in the source repository. Redirecting to its SHA-pinned copy…";
      }
      window.location.replace(match.url);
    })
    .catch(() => {
      if (status) {
        status.textContent = "The historical-download inventory could not be loaded. Use the Downloads page to retrieve the preserved file.";
      }
    });
})();
