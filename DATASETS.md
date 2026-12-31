# Data decisions

|Source and publisher|Coverage and fields|Quality, rights and decision|
|---|---|---|
|[Cold storage room time series](https://zenodo.org/records/15130001), Henrichs, Stoll and Krupitzer, University of Hohenheim via Zenodo|v1 published April 2025, collection dates unverified. Nine DHT22 loggers, date, time, temperature and humidity|Raw semicolon files may repeat headers. Preprocessed variant available. Open record, specific reuse terms and timezone require confirmation before use. Candidate for parsing and trend sensitivity only, no verified vaccine outcomes|
|[AI4I 2020](https://archive.ics.uci.edu/dataset/601/ai4i), UCI|10,000 synthetic industrial observations, air and process temperature, machine failure. No refrigerator observation period|Artificial labels and different machinery. Exclude from training. Verify licence before any reuse|

No verified linked vaccine, shipment, power outage and disposition series found in this search. Do not bundle external data. Record publisher, URL, licence evidence, file digest, units, original local timestamp, timezone, transformations, importer and rejection counts. Reject ambiguous times until mapped. Preserve raw row references and split by device and chronological period before evaluation.

Synthetic generation uses a seeded sequence per device, a cycling thermostat and a first-order approach toward ambient temperature with cooling disabled during outages. Door events increase heat gain. Add bounded sensor noise and inject packet faults separately. Store scenario version, seed, clock rate, event schedule and expected transitions. Calibrate only as an illustrative drill. Keep imported, generated and future device sources immutable and visibly distinct during replay.
