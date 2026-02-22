# 📚 Документация

*Собрано из 3 файлов: CONTRIBUTING.md, CHANGELOG.md, docs/.vale/styles/proselint/README.md*

---


## 📄 CONTRIBUTING.md

# How to Contribute

Welcome friend.

If you are reading this document then we're assuming you are looking for ways that you can help contribute to the devlopment of Aleph. Thank you, we really appreciate it! This document has been created to serve as a guide to help you navigate your way to your first contribution. Please read on to learn more.

Aleph is an open source project, and is under active development. We are always striving to make this project as easy, open, and transparent as possible for external contributors but we've got a long way to go. This document seeks to outline the best way to get started with contributing to Aleph, and will hopefully answer some of the questions that you may have.

## Code of Conduct

The Aleph team have adopted the [contributor covenant](https://www.contributor-covenant.org/) as the basis for its code of conduct and we expect all contributors to adhere to it. Please take some time to read the [code of conduct](https://github.com/alephdata/aleph/blob/main/CODE_OF_CONDUCT.md) so that you can understand what is expected of you and what will happen if you do something which is not tolerated.

## How to get support

If you're trying to install Aleph and need help, or if you are running Aleph and are experiencing problems then please:

1. [Read the Aleph Support Policy](https://github.com/alephdata/aleph/blob/main/SUPPORT.md) and understand under what
   rules we provide support to others. If you feel you fall within that
   group, please [get in touch](https://docs.aleph.occrp.org/get-in-touch).

2. Make sure you've [read the documentation](https://docs.aleph.occrp.org),
   especially the technical troubleshooting sections.

3. Only once you're **certain that the problem you are seeing is a bug**
   (and not a local configuration issue), file a report on GitHub for it.

## Working on issues

### Find the right task

A great place to start when looking for something to work on is our [project board](https://github.com/orgs/alephdata/projects/10). For experienced Aleph developers feel free to check our the [workboard](https://github.com/orgs/alephdata/projects/10/views/1). If this is your first time working on Aleph then it's probably a good idea to pick [something easy to work on](https://github.com/orgs/alephdata/projects/10/views/10). You can also find these issues on our [contribute page](https://github.com/alephdata/aleph/contribute). Regardless, once you've selected an issue please take a moment to assign it to yourself, this will stop anyone else from working on your issue.

If, after reviewing the list (or selecting an issue to work on) you'd like to reach out and talk to us then [get in touch](https://docs.aleph.occrp.org/get-in-touch).

### Forking and Branching

The Aleph team uses the Gitflow method of branching and merging. If you are not familiar with Gitflow then you can [read all about it here](https://www.atlassian.com/git/tutorials/comparing-workflows/gitflow-workflow). All new development work needs to happen on a branch. If this is your first time, you'll not have the ability to create branches directly from Aleph so will need to fork the repo. Once you've done this create an issue branch and commit all you changes to this. Make sure you set up [commit signing](https://docs.github.com/en/authentication/managing-commit-signature-verification/signing-commits) beforehand.

### Pull Requests

Like most teams we use pull requests to review code before accepting it into our codebase. Once you finished working on your issue you can create a pull request from your branch. We merge all work from issue branches into our 'develop' branch. This is then used for our staging server where we perform manual and automated smoke testing before finally committing changes to the 'main' branch in order to release a new version of Aleph.

## Development practices

### Versioning

The Aleph team try to follow the concepts of semantic versioning. This means that we'll release patch versions for bugfixes, minor versions for new features and non breaking changes to existing functionality and major versions for large features and breaking changes.

All significant changes are recorded in our [changelog file](https://github.com/alephdata/docs/blob/master/developers/changelog.md)

### Branches

Aleph uses two main branches. The **develop** branch is for any new work that needs to be merged into Aleph. If you have bugfixes, features, or any other changes you should open a pull request to the **develop** branch. As part of our release process we will merge all changes made to develop into the main branch just before a new release of the product. The main branch is designated as stable and should not be committed to directly.

### Code Formatting and Linting

We use automatic code formatters and linters to keep our code consistent and to spot bugs and style issues early in the process. For Python code, we use [black](https://black.readthedocs.io/en/stable/) and [ruff](https://beta.ruf

---


## 📄 CHANGELOG.md

## 3.15.4 (02-11-2023)
- Helm chart now makes use of k8s autoscaling/v2 API, requiring Kubernetes 1.23+

## 3.15.3 (26-10-2023)
- Reduced docker image size
- Updated SECURITY.md
- New user guide
- Make it possible to manually trigger a docs deployment by @tillprochaska in #3226
- Added redirects for the old user guide
- Updates to the dev environment (note the postgres container version upgrade)
- Fix multiple token highlighting in search results
- Updated dependencies

## 3.15.1 (08-09-2023)
- Document how to enable IAM role-based auth between EC2 and S3
- Add a simple script to generate test emails
- Derive "safeHtml" from all "bodyHtml" values
- Fix user guide link
- Recommend ingest-file 3.19.2
- Updated dependencies

## 3.14.3 (28-06-2023)
- Introduced two new Settings which controll the scroll window of ElasticSearch queries made during xref operations:
    - ALEPH_XREF_SCROLL (defaults to 5m) is the 'scroll' parameter used on ES scan() calls for xref operations and configures how long a consistent view of the index should be maintained for scrolled search
    - ALEPH_XREF_SCROLL_SIZE (defaults to 1000) is the 'size' parameter used on ES scan() calls for xref operations
    and configures the size (per shard) of the batch sent for each iteration of a scan
- Updated translations
- Removed unneccessary packages from the UI Docker image

## 3.14.1 (11-05-2023)
- Support for error tracking via Sentry
- Fix a flaky UI test (#3011)
- Reference ghcr.io docker repository everywhere
- Configure bump2version to keep versions in contrib/ up-to-date
- Bump ingest-file to 3.18.4

## 3.14.0 (30-03-2023)

- Numerous library upgrades
- Updated Timelines feature. Timeslines are now more user friendly, better to look at and come with a new chart view that allow you to see your timelines on a line.

## 3.13.1-rc1 (09-11-2022)

- Library upgrades
- New version of ingest-file library
- New minor version of followthemoney
- FtM version is now displayed in the about us page
- fixed issue with some redirects not working correctly
- Updated the JSON log format

## 3.13.0 (21-11-2022)

- Library upgrades
- Minor fixes
- Updated Aleph to use Blueprint 4 (previous version was blueprint3)
- react-ftm has now been re-integrated with Aleph. The react-ftm library will now be deprecated
- Fixed the icon colour and alignment in network diagrams
- Fixed issue with scroll position resetting
- Fix investigation sidebar width
- Handle off-by-one bug in table viewer

## 3.12.7

- Library upgrades
- Minor fixes
- Updated to react-ftm v2.6.8, this release contains some small bugfixes and accessibility improvements
- improvements to highlighting in search results. We now display highlighted results within the raw text documents.
- Better handling of status messages without the need for Aleph re-deployment
- Updated contact details
- Updated custom settings in Aleph. There is now a mechanism for setting these via environment variables.

## 3.12.7-rc3 (2022-10-05)

- Reverted the updates to authlib which caused oauth functionality to fail in Aleph

## 3.12.7-rc2 (2022-10-04)

- Removed debugging code form some parts of the UI and improved linting to check for these things in the future
- Fixed an issue that was preventing Aleph from upgrading internally at OCCRP
- Added CHANGELOG notes

## 3.12.7-rc1 (2022-10-03)

- Numerous library upgrades
- Updated to react-ftm v2.6.8, this release contains some small bugfixes and accessibility improvements
- Fixed a small QoL issue where the button for hiding the left hand menu was hidden most of the time
- Made some changes to improve the highlighting in search results. Specifically we now display highlighted results within the raw text documents.
- Implemented a new way for handling status messages and displaying these to your users
- Updates details for contacting OCCRP
- Updated the way in which we approach custom settings in Aleph. There is now a mechanism for setting these via environment variables.

## 3.12.6 (2022-07-25)

- Develop QoL updates. Introduced prettier and eslint builds for github. Update code to meet new standards. Introduced the concept of RC versions for Aleph. Introduced Feature and Bugfix forms for easier issue creation. Bumped numerous libraries.

- Fixed bug where you could hit an infinite scroll if the API returned inconsistent results.

## 3.12.4 (2022-06-13)

- The histogram feature used for dates now allows you to zoom in and out to get a better view of the dates that are important to you. Note that histograms aren't yet great with vague dates (January 2021, 1984) so dates with no day or month will default to the first day of the month, year.
- Update pyjwt requirement from <2.4.0,>=2.0.1 to >=2.0.1,<2.5.0
- Bump react-ftm
- Bump followthemoney from 2.9.4 to 2.9.5
- Bump @formatjs/intl-relativetimeformat from 10.0.1 to 11.0.1
- Bump followthemoney from 2.9.3 to 2.9.4
- Bump @alephdata/followthemoney from 2.9.3 to 2.9.4 in /ui
- Bump alembic from 1.7.7 to 1.8.0 (#2296)
- Bump j

---


## 📄 docs/.vale/styles/proselint/README.md

Copyright © 2014–2015, Jordan Suchow, Michael Pacer, and Lara A. Ross
All rights reserved.

Redistribution and use in source and binary forms, with or without modification, are permitted provided that the following conditions are met:

1. Redistributions of source code must retain the above copyright notice, this list of conditions and the following disclaimer.

2. Redistributions in binary form must reproduce the above copyright notice, this list of conditions and the following disclaimer in the documentation and/or other materials provided with the distribution.

3. Neither the name of the copyright holder nor the names of its contributors may be used to endorse or promote products derived from this software without specific prior written permission.

THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS "AS IS" AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT LIMITED TO, THE IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE ARE DISCLAIMED. IN NO EVENT SHALL THE COPYRIGHT HOLDER OR CONTRIBUTORS BE LIABLE FOR ANY DIRECT, INDIRECT, INCIDENTAL, SPECIAL, EXEMPLARY, OR CONSEQUENTIAL DAMAGES (INCLUDING, BUT NOT LIMITED TO, PROCUREMENT OF SUBSTITUTE GOODS OR SERVICES; LOSS OF USE, DATA, OR PROFITS; OR BUSINESS INTERRUPTION) HOWEVER CAUSED AND ON ANY THEORY OF LIABILITY, WHETHER IN CONTRACT, STRICT LIABILITY, OR TORT (INCLUDING NEGLIGENCE OR OTHERWISE) ARISING IN ANY WAY OUT OF THE USE OF THIS SOFTWARE, EVEN IF ADVISED OF THE POSSIBILITY OF SUCH DAMAGE.


---

