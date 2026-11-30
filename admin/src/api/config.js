export const API_BASE_URL =
  import.meta.env.VITE_API_URL || (import.meta.env.PROD ? '/api' : 'http://localhost:4000');
export const STOREFRONT_URL =
  import.meta.env.VITE_STOREFRONT_URL || (import.meta.env.PROD ? '/' : 'http://localhost:3000');
