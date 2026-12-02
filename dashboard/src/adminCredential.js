// Admin login credential as a salted PBKDF2-SHA256 hash of "user:password".
// Generate it locally with:  npm run admin-hash   (never commit the password itself).
// null = admin login disabled.
//
// Note: the dashboard is a static site, so this check runs in the browser and cannot truly protect
// anything; the admin views only show data that is public in the repository anyway. The hash keeps the
// password out of the published code; choose a long password that is not used anywhere else.
export const ADMIN_CREDENTIAL = { salt: "6102877bfa65fdd5eb9aac329b993c86", iterations: 210000, hash: "6242f8731393d9056c5a340ca1f1dbb68474485030cc9647e23de00ee1a8e5a2" };
