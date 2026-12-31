# Colours of Scripture

**Free Bible colour-by-number software for everyone.**

## Why we created this project

Colours of Scripture was created out of a desire to provide a completely free, advertisement-free Bible colouring experience for anyone interested in exploring Scripture through art.

The project began when a friend expressed an interest in Bible colour-by-number applications. We wanted to provide an alternative without intrusive advertisements, subscriptions, tracking or financial barriers.

Our hope is that this software brings enjoyment, encouragement and opportunities to reflect on God's Word through Jesus Christ.

## Play for free

[Play Colours of Scripture online](https://colours-of-scripture.evergreencastle64.chatgpt.site)

No login is required. For offline use, download the repository or release archive, extract it and open `dist/index.html` in a modern browser. All application code, artwork and Scripture are embedded. There is no build step or runtime dependency. The HTML file can also be used on its own; local file storage and downloads may vary by browser. Export your progress before clearing browser storage or moving files.

## Our commitments

- No advertising.
- No subscriptions or in-app purchases.
- No registration requirements.
- No application-level tracking or analytics.
- No deliberately restricted premium content.
- Free and open-source software.
- Respect for user privacy.
- Offline-capable gameplay.
- Scripture freely available to everyone.

Progress is stored locally in your browser where supported. The hosting platform and GitHub may process ordinary access logs and account data under their respective policies; offline play avoids contacting a host. No GitHub account is needed to play.

## Request for comments and feedback

We warmly welcome feedback from anyone interested in using, improving or contributing to Colours of Scripture.

Please use [GitHub Issues](https://github.com/HolySpiritJesus/colours-of-scripture/issues) or [Discussions](https://github.com/HolySpiritJesus/colours-of-scripture/discussions) where enabled to share:

- Your experience using the application.
- Suggestions for improvements.
- Requests for additional biblical illustrations.
- Accessibility recommendations.
- Technical problems or bugs.
- Ideas for future features.

Versions 0.2.0, 0.3.0 and 0.4.0 incorporate feedback from an early user. Earlier releases remain available; future versions may respond to community needs. Please avoid including private information in public feedback.

## Software freedom and licensing

Colours of Scripture is free software licensed under the GNU General Public License, version 3 or any later version ([GPL-3.0-or-later](LICENSE)).

Everyone is free to:

- Run the software for any purpose.
- Study how it works.
- Modify it to suit their needs.
- Redistribute copies.
- Distribute modified versions under the applicable GPL terms.

The copyleft provisions protect these freedoms for future recipients of distributed versions. We provide the application at no cost; the GPL itself permits charging for redistribution. It is a strong copyleft licence rather than an assertion that one licence is universally the freest.

Original biblical illustrations are dedicated to the public domain under [CC0 1.0](CC0-1.0.txt), to the extent copyright exists and the dedicator has rights to do so.

Scripture quotations are from the public-domain World English Bible British Edition. The translation name is used descriptively; see [Scripture and artwork provenance](PROVENANCE.md).

## Current release

Version 0.4.0 — Community feedback beta.

Thirteen original biblical illustrations and 1,170 interactive colouring regions. Five new scenes: The Cross of New Life (183), Christmas and New Year with Jesus (150), King David — Psalm 23 (128), Mary worshipping beside baby Jesus (123), Jesus — I Have Overcome the World (145). All eight previous pictures and region IDs remain unchanged. Choose a scene and numbered colour, tap matching regions, use zoom, hint, undo and reset, export/import progress or save your visible artwork as SVG.

This is a standalone HTML5 application, not a native Android or iOS app or an installable PWA. The source in `dist/` matches the published beta. The original vector geometry is recorded in `dist/artwork_manifest.json`; seven standalone numbered SVG illustrations are also available in `dist/`.

## Development and tests

Edit `dist/index.html` and keep the artwork manifest consistent. Run `node test_logic.cjs` with Node.js (no packages required). The automated tests use a minimal DOM shim, not a real touchscreen/browser test. See [contribution guidelines](CONTRIBUTING.md).

**Created to share freely, with love, in the name of Jesus Christ.**

To God be the glory.
