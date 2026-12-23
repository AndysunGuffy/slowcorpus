# 5 分钟零成本上线指南：注册 `slowcorpus.com` + GitHub 私有仓库 + Cloudflare Pages

本指南帮助你用 **¥0 服务器月费、免 ICP 备案** 的方式，将每日构建的个人双语精读站点上线到 **`slowcorpus.com`**。

## 第 1 步：注册 `slowcorpus.com`
- **路线 A（最推荐）**：直接在 [Cloudflare Dashboard](https://dash.cloudflare.com/) → **Domain Registration → Register Domains** 搜索并注册 `slowcorpus.com`（约 `$10.44/年` ICANN 批发价，续费不涨价，无需手动改 DNS）。
- **路线 B（GoDaddy，支持支付宝/银联）**：在 GoDaddy 搜索 `slowcorpus.com`，结账将年限改为 **1 年**，取消勾选附加保护/邮箱包；买完后在 GoDaddy DNS 中将 Nameservers 改为 Cloudflare 分配的两个 `*.ns.cloudflare.com`。
- 本地 `.env` 已为你预配好：
  ```env
  CUSTOM_DOMAIN=slowcorpus.com
  ```
  运行 `.venv/bin/corpus build-site` 后会自动生成 `site_dist/CNAME`、`.nojekyll` 和 `_headers`。

## 第 2 步：将域名 DNS 免费托管至 Cloudflare
1. 登录 [Cloudflare Dashboard](https://dash.cloudflare.com/) → **Add a site** → 输入你的域名（选 **Free ¥0** 套餐）。
2. Cloudflare 会给你两个 Nameserver 地址（如 `alice.ns.cloudflare.com`、`bob.ns.cloudflare.com`）。
3. 回到 GoDaddy 域名管理 → **DNS → Nameservers → Change Nameservers**，填入 Cloudflare 给的两个地址（约 5~15 分钟生效）。

## 第 3 步：推送静态站点到 GitHub 私有仓库并绑定 Cloudflare Pages
1. 在 GitHub 新建一个 **Private（私有）仓库**，例如 `inkcorpus`。
2. 在本地项目根目录关联远端并推送静态分支：
   ```bash
   cd /Users/mac/Developer/03_bilingual_corpus
   git remote add origin git@github.com:<你的用户名>/inkcorpus.git
   git push -u origin main
   ./scripts/publish_cloudflare_or_gh.sh
   ```
3. 回到 Cloudflare Dashboard → **Workers & Pages → Create → Pages → Connect to Git**：
   - 选择你的私有仓库 `inkcorpus`
   - **Production branch**：选择 `gh-pages`
   - **Build command**：留空（因为 `site_dist/` 已在本地构建好）
   - **Build output directory**：`/`
4. 部署成功后，在 Cloudflare Pages 项目 → **Custom domains** 中绑定 `inkcorpus.com`，Cloudflare 会自动签发免费 HTTPS 证书！

此后每次本地跑完每日精选，只需执行 `./scripts/publish_cloudflare_or_gh.sh`，30 秒全球刷新上线。
