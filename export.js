// ==UserScript==
// @name         GeoGuessr Result Export
// @description  Export a Geoguessr game result as a csv, format: lat, long, score
// @version      1.0
// @author       zxn
// @match        *://*.geoguessr.com/*
// @icon         https://www.google.com/s2/favicons?domain=geoguessr.com
// @grant        unsafeWindow
// @run-at       document-start
// @namespace    https://greasyfork.org/en/users/1560840-zxn
// @license      MIT
// @require     http://ajax.googleapis.com/ajax/libs/jquery/1.2.6/jquery.js
// @downloadURL https://update.greasyfork.org/scripts/562841/GeoGuessr%20TW%20Flag%20Redactor.user.js
// @updateURL https://update.greasyfork.org/scripts/562841/GeoGuessr%20TW%20Flag%20Redactor.meta.js
// ==/UserScript==

function checkGameMode() {
    return location.pathname.includes("/game/") || location.pathname.includes("/challenge/");
};

let added = false;
let lastGameTag = null;
async function addDownloadButton() {
    const gameTag = location.href.substring(location.href.lastIndexOf('/') + 1)
    if (lastGameTag === gameTag && added) return;

    console.warn("Adding download button...");
    const wrapper = document.querySelector('div[class*="standard-final-result_wrapper"]');
    if (!wrapper) {
        console.warn("Download button wrapper not found");
        return;
    }

    const container = document.createElement('div');
    container.style.padding = '10px';

    const button = document.createElement('button');
    button.textContent = 'Download Result';
    button.style.padding = '8px 16px';
    button.style.backgroundColor = '#4CAF50';
    button.style.color = 'white';
    button.style.border = 'none';
    button.style.borderRadius = '4px';
    button.style.cursor = 'pointer';
    button.style.fontSize = '14px';

    button.addEventListener('click', () => {
        if (result) {
            const dataStr = JSON.stringify(result, null, 2);
            const dataBlob = new Blob([dataStr], { type: 'application/json' });
            const url = URL.createObjectURL(dataBlob);
            const link = document.createElement('a');
            link.href = url;
            link.download = `geoguessr-result-${Date.now()}.json`;
            document.body.appendChild(link);
            link.click();
            document.body.removeChild(link);
            URL.revokeObjectURL(url);
        } else {
            alert('No result data available');
        }
    });

    container.appendChild(button);
    wrapper.appendChild(container);
    console.log("Download button added successfully");

    added = true;
    lastGameTag = gameTag;
}

async function checkGame() {
    const gameTag = location.href.substring(location.href.lastIndexOf('/') + 1)
    let apiUrl = "https://www.geoguessr.com/api/v3/games/"+gameTag;
    if (location.pathname.includes("/challenge/")) {
        apiUrl = "https://www.geoguessr.com/api/v3/challenges/"+gameTag+"/game";
    }
    const res = await fetch(apiUrl);
    const out = await res.json();
    console.log("Result:", out);
    return out;
};


let result = null;
async function ReadResult() {
    console.warn("Reading result...");
    if (result == null && document.querySelector('p[class*="result-overlay-2025_overlayTotalScore"]')) {
        console.warn("Result found, reading...");
        result = await checkGame();
    }
}

let lastDoCheckCall = 0;
new MutationObserver(async (mutations) => {
    if (!checkGameMode() || lastDoCheckCall >= (Date.now() - 1000)) return;
    lastDoCheckCall = Date.now();
    await ReadResult();
    await addDownloadButton();
}).observe(document.body, { subtree: true, childList: true });
