# Data directory

Store data by source domain and keep each dataset's source manifest beside the dataset.

Each dataset should record:
- dataset identifier and version;
- authoritative source URL and publisher;
- edition/release date and acquisition date;
- exact source filename, byte size, and SHA-256 (only after acquisition);
- license/access and redistribution constraints;
- units, worksheet/table mapping, and extraction method;
- validation and independent spot-check results;
- known limitations and promotion status.

Do not place unverified third-party copies in a production catalog. Keep raw source files immutable; put normalized extracts in a separate, reproducible location and link them to the raw-source checksum.
