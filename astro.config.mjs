import { defineConfig } from 'astro/config';

export default defineConfig({
  output: 'static',
  site: 'https://norpetro.com',
  i18n: {
    defaultLocale: 'en',
    locales: ['en', 'es', 'fr'],
    routing: {
      prefixDefaultLocale: false,
    },
  },
});
