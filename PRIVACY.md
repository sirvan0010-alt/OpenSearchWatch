# Privacy and data minimization

OpenSearchWatch is intentionally not a people-identification system.

## Public notice metadata
The local collector stores only:
- notice category (Red or Yellow);
- opaque notice identifier;
- official source URL;
- retrieval timestamp and collector version.

It does **not** retrieve or store names, photographs, face images, date of birth, physical descriptions, allegations, addresses or other detailed personal data. The local index is excluded from Git by default.

## Camera events
Camera integrations may forward generic device-health or motion-event metadata to a local service. They must not transmit video, snapshots, audio, face crops, license plates or identity labels. Event data should remain local and be deleted quickly according to the owner's documented retention policy.

## No identity inference
A camera event is not evidence that a person is wanted or missing. No similarity score, face match or automated identity claim is produced. Any real-world observation must be assessed by a human and communicated directly to the relevant authority through its official channel.

## Data subject and source corrections
If an official notice is withdrawn or changed, users must rely on the current original source. Local indexes are caches, not authoritative records. The collector refreshes them on each run; stale caches must not be used to make decisions.
