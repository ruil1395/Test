# 📚 Документация

*Собрано из 91 файлов: README.md, src/engine/source/proto/include/eMessages/readme.md, src/engine/source/proto/readme.md, src/shared_modules/router/readme.md, docs/README.md, docs/ref/getting-started/installation.md, CHANGELOG.md, docs/ref/description.md, docs/SUMMARY.md, docs/dev/build-sources.md, docs/dev/run-sources.md, docs/dev/setup.md, docs/ref/README.md, docs/ref/architecture.md, docs/ref/backup-restore.md, docs/ref/compatibility.md, docs/ref/configuration.md, docs/ref/getting-started/README.md, docs/ref/getting-started/packages.md, docs/ref/getting-started/requirements.md, docs/ref/glossary.md, docs/ref/modules/README.md, docs/ref/modules/agent_info/README.md, docs/ref/modules/agent_info/api-reference.md, docs/ref/modules/agent_info/architecture.md, docs/ref/modules/agent_info/configuration.md, docs/ref/modules/agent_info/database-schema.md, docs/ref/modules/control/README.md, docs/ref/modules/control/architecture.md, docs/ref/modules/engine/README.md, docs/ref/modules/engine/api-events-reference.md, docs/ref/modules/engine/api-reference.md, docs/ref/modules/engine/architecture.md, docs/ref/modules/engine/internal-tools.md, docs/ref/modules/engine/ref-helper-functions.md, docs/ref/modules/engine/ref-output.md, docs/ref/modules/engine/ref-parser.md, docs/ref/modules/fim/README.md, docs/ref/modules/fim/api-reference.md, docs/ref/modules/fim/architecture.md, docs/ref/modules/fim/configuration.md, docs/ref/modules/fim/database-schema.md, docs/ref/modules/inventory-sync/README.md, docs/ref/modules/inventory-sync/api-reference.md, docs/ref/modules/inventory-sync/architecture.md, docs/ref/modules/inventory-sync/configuration.md, docs/ref/modules/inventory-sync/flatbuffers.md, docs/ref/modules/inventory-sync/test-tools.md, docs/ref/modules/remoted/README.md, docs/ref/modules/remoted/architecture.md, docs/ref/modules/remoted/configuration.md, docs/ref/modules/remoted/event-protocol.md, docs/ref/modules/remoted/quick-reference.md, docs/ref/modules/remoted/stateless-metadata.md, docs/ref/modules/rootcheck/README.md, docs/ref/modules/rootcheck/architecture.md, docs/ref/modules/rootcheck/configuration.md, docs/ref/modules/rootcheck/output-samples.md, docs/ref/modules/sca/README.md, docs/ref/modules/sca/api-reference.md, docs/ref/modules/sca/architecture.md, docs/ref/modules/sca/configuration.md, docs/ref/modules/sca/database-schema.md, docs/ref/modules/sca/output-samples.md, docs/ref/modules/syscollector/README.md, docs/ref/modules/syscollector/api-reference.md, docs/ref/modules/syscollector/architecture.md, docs/ref/modules/syscollector/configuration.md, docs/ref/modules/syscollector/database-schema.md, docs/ref/modules/syscollector/events.md, docs/ref/modules/utils/flatbuffers/README.md, docs/ref/modules/utils/schema-validator/README.md, docs/ref/modules/utils/schema-validator/api-reference.md, docs/ref/modules/utils/schema-validator/integration-guide.md, docs/ref/modules/utils/sync-protocol/README.md, docs/ref/modules/utils/sync-protocol/api-reference.md, docs/ref/modules/utils/sync-protocol/integration-guide.md, docs/ref/modules/utils/sync-protocol/lifecycle.md, docs/ref/modules/utils/sync-protocol/persistence-performance.md, docs/ref/modules/utils/sync-protocol/sequence-diagrams.md, docs/ref/modules/vulnerability-scanner/README.md, docs/ref/modules/vulnerability-scanner/api-reference.md, docs/ref/modules/vulnerability-scanner/architecture.md, docs/ref/modules/vulnerability-scanner/configuration.md, docs/ref/modules/vulnerability-scanner/events.md, docs/ref/modules/vulnerability-scanner/flatbuffers.md, docs/ref/modules/vulnerability-scanner/test-tools.md, docs/ref/performance.md, docs/ref/security.md, docs/ref/uninstall.md, docs/ref/upgrade.md*

---


## 📄 README.md

# Wazuh

[![Slack](https://img.shields.io/badge/slack-join-blue.svg)](https://wazuh.com/community/join-us-on-slack/)
[![Email](https://img.shields.io/badge/email-join-blue.svg)](https://groups.google.com/forum/#!forum/wazuh)
[![Documentation](https://img.shields.io/badge/docs-view-green.svg)](https://documentation.wazuh.com)
[![Documentation](https://img.shields.io/badge/web-view-green.svg)](https://wazuh.com)
[![Coverity](https://scan.coverity.com/projects/10992/badge.svg)](https://scan.coverity.com/projects/wazuh-wazuh)
[![Twitter](https://img.shields.io/twitter/follow/wazuh?style=social)](https://twitter.com/wazuh)
[![YouTube](https://img.shields.io/youtube/views/peTSzcAueEc?style=social)](https://www.youtube.com/watch?v=peTSzcAueEc)


Wazuh is a free and open source platform used for threat prevention, detection, and response. It is capable of protecting workloads across on-premises, virtualized, containerized, and cloud-based environments.

Wazuh solution consists of an endpoint security agent, deployed to the monitored systems, and a management server, which collects and analyzes data gathered by the agents. Besides, Wazuh has been fully integrated with the Elastic Stack, providing a search engine and data visualization tool that allows users to navigate through their security alerts.

## Wazuh capabilities

A brief presentation of some of the more common use cases of the Wazuh solution.

**Intrusion detection**

Wazuh agents scan the monitored systems looking for malware, rootkits and suspicious anomalies. They can detect hidden files, cloaked processes or unregistered network listeners, as well as inconsistencies in system call responses.

In addition to agent capabilities, the server component uses a signature-based approach to intrusion detection, using its regular expression engine to analyze collected log data and look for indicators of compromise.

**Log data analysis**

Wazuh agents read operating system and application logs, and securely forward them to a central manager for rule-based analysis and storage. When no agent is deployed, the server can also receive data via syslog from network devices or applications.

The Wazuh rules help make you aware of application or system errors, misconfigurations, attempted and/or successful malicious activities, policy violations and a variety of other security and operational issues.

**File integrity monitoring**

Wazuh monitors the file system, identifying changes in content, permissions, ownership, and attributes of files that you need to keep an eye on. In addition, it natively identifies users and applications used to create or modify files.

File integrity monitoring capabilities can be used in combination with threat intelligence to identify threats or compromised hosts. In addition, several regulatory compliance standards, such as PCI DSS, require it.

**Vulnerability detection**

Wazuh agents pull software inventory data and send this information to the server, where it is correlated with continuously updated CVE (Common Vulnerabilities and Exposure) databases, in order to identify well-known vulnerable software.

Automated vulnerability assessment helps you find the weak spots in your critical assets and take corrective action before attackers exploit them to sabotage your business or steal confidential data.

**Configuration assessment**

Wazuh monitors system and application configuration settings to ensure they are compliant with your security policies, standards and/or hardening guides. Agents perform periodic scans to detect applications that are known to be vulnerable, unpatched, or insecurely configured.

Additionally, configuration checks can be customized, tailoring them to properly align with your organization. Alerts include recommendations for better configuration, references and mapping with regulatory compliance.

**Incident response**

Wazuh agents provide out-of-the-box active responses to perform various countermeasures to address active threats, such as blocking access to a system from the threat source when certain criteria are met.

In addition, Wazuh can be used to remotely run commands or system queries on agents, identifying indicators of compromise (IOCs) and helping perform other live forensics or incident response tasks.

**Regulatory compliance**

Wazuh provides some of the necessary security controls to become compliant with industry standards and regulations. These features, combined with its scalability and multi-platform support help organizations meet technical compliance requirements.

Wazuh is widely used by payment processing companies and financial institutions to meet PCI DSS (Payment Card Industry Data Security Standard) requirements. Its web user interface provides reports and dashboards that can help with this and other regulations (e.g. GPG13 or GDPR).

**Cloud security**

Wazuh helps monitoring cloud infrastructure at an API level, using integration modules that are able to pull security data from well

---


## 📄 src/engine/source/proto/include/eMessages/readme.md


Do not edit the files  pb.cc/pb/h in this directory. They are generated from /source/proto/generateCode.sh


---


## 📄 src/engine/source/proto/readme.md

# Intro Engine Message Protocol Buffers (eMessage)

The `generateCode.sh` script formats and generates the code for all *.proto files in the src folder and saves them
to the include folder. This Script will be executed during compilation as long as the `protoc` compiler is installed on the system.
The script also has the functionality of deleting all the files generated by protobuf when regenerating, avoiding the existence of obsolete files.
CMake takes care of finding all the *.cpp/hpp files in the include folder and generating the corresponding static library.

Style guide: https://protobuf.dev/programming-guides/style/ </br>
syntax: Proto3  </br>
proto version: 12.21  </br>
clang-format.style: "Engine proyect style"  </br>
## Protocol Compiler Installation

### Ubuntu 22.04


```bash
apt-get update
# Instal protobuff compiler dependencies
apt-get install -y g++ git curl gnupg clang-format
# Install bazel (https://bazel.build/install/ubuntu?hl=en)
# Add Bazel distribution URI as a package source
curl -fsSL https://bazel.build/bazel-release.pub.gpg | gpg --dearmor > bazel.gpg
mv bazel.gpg /etc/apt/trusted.gpg.d/
echo "deb [arch=amd64] https://storage.googleapis.com/bazel-apt stable jdk1.8" | tee /etc/apt/sources.list.d/bazel.list
# Install and update Bazel 5.4.0 (Bazel 6 is not supported by protobuff yet)
apt update && apt install -y bazel-5.4.0 && apt full-upgrade
# Remove the symbolic link to the old version
rm /usr/bin/bazel
# Create a symbolic link to the new version
ln -s /usr/bin/bazel-5.4.0 /usr/bin/bazel
# Check the version
bazel --version

# Install protoc (https://github.com/protocolbuffers/protobuf/blob/main/src/README.md)
cd ~
# Get the source code
git clone https://github.com/protocolbuffers/protobuf.git
cd protobuf
# Checkout the version
git checkout v21.12
# Update submodules
git submodule update --init --recursive
# Build
bazel build :protoc :protobuf
# Install
cp bazel-bin/protoc /usr/local/bin
```


---

