const AllConfig = {
  dev: {
    api: {
      baseUrl: 'http://localhost:8000/',
    },
  },
  prod: {
    api: {
      baseUrl: 'https://api.beenition.com/',
    },
  },
};

let config;

switch (process.env.MODE) {
  case 'dev':
    config = AllConfig.dev;
    break;
  case 'prod':
    config = AllConfig.prod;
    break;
  default:
    config = AllConfig.prod;
    break;
}
export default config;
