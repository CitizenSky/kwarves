import { setLanguage } from '../src/i18n.js';

// Component tests assert the German source texts unless a test switches the language itself.
setLanguage('de', false);
