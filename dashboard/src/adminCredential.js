// Admin login credential as a salted PBKDF2-SHA256 hash of "user:password".
// Generate it locally with:  npm run admin-hash   (never commit the password itself).
// null = admin login disabled.
//
// Note: the dashboard is a static site, so this check runs in the browser and cannot truly protect
// anything; the admin views only show data that is public in the repository anyway. The hash keeps the
// password out of the published code; choose a long password that is not used anywhere else.
export const ADMIN_CREDENTIAL = null;
