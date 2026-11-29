const path=require('node:path');
const root=path.resolve(__dirname,'../..');
// PORTFOLIO_VARIANT=b2c builds a local-only home from src/variants/b2c into dist-b2c/.
const variant=process.env.PORTFOLIO_VARIANT||'';
if(variant&&!/^[a-z0-9-]+$/.test(variant))throw Error('PORTFOLIO_VARIANT must be lowercase letters, digits or hyphens');
module.exports={root,variant,src:path.join(root,'src'),dist:path.join(root,variant?'dist-'+variant:'dist'),build:path.join(root,'.build'),assets:path.join(root,'src/assets')};
