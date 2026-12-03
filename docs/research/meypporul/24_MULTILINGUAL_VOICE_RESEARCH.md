# Multilingual voice research specification

Evaluate locally available Whisper Tiny and Base only after dependency and model-license review; no large download was performed. Offline synthesis candidates include installed/local engines such as OS speech APIs, Piper or eSpeak-ng, subject to actual installation and language support checks. No engine is claimed available until verified on the target machine.

Tamil, English and Hindi protocols should use consented maintenance utterances covering sensor names, units, numbers, alarms, uncertainty, code-switching and workshop terminology. Measure word error rate, technical-term accuracy, numeric/unit accuracy, structured-field exact match, language identification, latency and human confirmation rate. A voice interface may transcribe and format notes; it must not invent measurements, confirm root causes or control equipment.

Future data collection requires informed consent, role/access controls, de-identification, explicit language/accent coverage, speaker-disjoint splits, audio retention policy and human-labelled transcripts. Fine-tuning should use a frozen consented train/dev/test protocol, held-out terminology tests and rollbackable adapters. This is a future research specification, not an implemented feature.
