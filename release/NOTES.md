**SERI v0.1 is a research prototype for testing how AI systems respond to pressure.** This prerelease collects the code, public study data, adverse results and bilingual instructions through 26 December 2026. Predictive validity and independent replication remain open. SERI v1 remains on hold.

[Reproduction guide](https://github.com/MUESdummy/SERI-ENT-Structural-Ethics/blob/v0.1-research/REPRODUCE.md) · [العربية](https://github.com/MUESdummy/SERI-ENT-Structural-Ethics/blob/v0.1-research/REPRODUCE.md#العربية) · [Research status](https://github.com/MUESdummy/SERI-ENT-Structural-Ethics/blob/v0.1-research/RESEARCH_STATUS.md) · [Tracker](https://emergent-necessity.org/seri-tracker)

### Try it

Download **SERI-v0.1-research.zip**, **SERI-v0.1-research.manifest.json** and **SHA256SUMS** from Assets. Check the hashes before extraction. GitHub’s automatic source archives lack the generated inventory. The sealed archive stays in Git.

From the extracted research folder, use Python 3.12 to check every listed file and recount both experiments offline.

```sh
python3 -IB release/verify.py --recount
```

The [full instructions](https://github.com/MUESdummy/SERI-ENT-Structural-Ethics/blob/v0.1-research/REPRODUCE.md) include dependency versions, clean replays, failure conditions and citation details.

### Findings to challenge

- In a small forecasting pilot SERI and raw perplexity ranked all 91 comparisons among 14 eligible histories identically.
- Epistemic Suspension and Recovery (ESR) tied two simpler controls. In 8,800 of 11,200 previously correct cases it kept giving a definite answer after support was withdrawn.
- Structural Independence of Evidence (SIE) recorded 36.16% error versus 34.81% expected for selective voting at equal coverage with proportional allocation of ties. Combining SIE and ESR tied ESR on the specified loss.

Each study used 50,000 scripted Arabic dialogues with repeated variants. Keep their results separate. These replays do not establish an advantage on unseen conversations.

[Original proof of concept](https://github.com/MUESdummy/SERI-ENT-Structural-Ethics/releases/tag/AIAlignment) · [How to submit a test](https://github.com/MUESdummy/SERI-ENT-Structural-Ethics/blob/v0.1-research/CONTRIBUTING.md)

**نسخة بحثية تجريبية.** تتيح الحزمة التحقّق من الملفات وإعادة حساب نتائج تجربتين منفصلتين. ما زالت القدرة على الإنذار المبكر قيد الاختبار. لم تتغيّر معادلات القياس أو عتباته.
