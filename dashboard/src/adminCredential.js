// Admin login credential as a salted PBKDF2-SHA256 hash of "user:password".
// Generate it locally with:  npm run admin-hash   (never commit the password itself).
// null = admin login disabled.
//
// Note: the dashboard is a static site, so this check runs in the browser and cannot truly protect
// anything; the admin views only show data that is public in the repository anyway. The hash keeps the
// password out of the published code; choose a long password that is not used anywhere else.
export const ADMIN_CREDENTIAL = { salt: "5fa7d3a6dfeaa4899532bed62fa5712f", iterations: 210000, hash: "cb713f7e9e58751e6b19933332daa2d5cd691b8c30e35c21437b2c705acb0bce" };
