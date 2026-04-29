import { createClient } from '@hey-api/client-fetch';
import config from '@/app/config';
export default createClient({ baseUrl: config.api.baseUrl });
