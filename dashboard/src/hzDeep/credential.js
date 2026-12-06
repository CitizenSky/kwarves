// HZ Deep Search page lock: a privacy screen only (static site, data files stay public).
// Salted PBKDF2-SHA256 of "hz-deep:<password>", same scheme as src/adminCredential.js.
export const HZ_DEEP_CREDENTIAL = { user: "hz-deep", salt: "ebba75d22c26521d8139a683cbfb7d1b", iterations: 210000, hash: "2543b8e295f1781aa8bd1d69b574371ffe94779d9f2401beed66046191a658de" };
