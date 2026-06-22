import { en, type TranslationKey } from './en';
import { es } from './es';
import { fr } from './fr';

export type { TranslationKey };
export type Locale = 'en' | 'es' | 'fr';

const translations = { en, es, fr } as Record<Locale, typeof en>;

export function t(locale: Locale, key: TranslationKey): string {
  return (translations[locale]?.[key] ?? translations.en[key] ?? key) as string;
}

export function getLocalePath(locale: Locale, page: 'home' | 'mexico' | 'usa' | 'canada' | 'dashboard'): string {
  const paths: Record<Locale, Record<string, string>> = {
    en: { home: '/', mexico: '/mexico', usa: '/united-states', canada: '/canada', dashboard: '/dashboard' },
    es: { home: '/es/', mexico: '/es/mexico', usa: '/es/estados-unidos', canada: '/es/canada', dashboard: '/es/tablero' },
    fr: { home: '/fr/', mexico: '/fr/mexique', usa: '/fr/etats-unis', canada: '/fr/canada', dashboard: '/fr/carte' },
  };
  return paths[locale][page];
}

export function localeFromUrl(url: URL): Locale {
  const p = url.pathname;
  if (p.startsWith('/es')) return 'es';
  if (p.startsWith('/fr')) return 'fr';
  return 'en';
}
