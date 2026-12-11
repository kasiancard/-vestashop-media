# VestaShop Media Library

A reusable public image library for VestaShop and other projects.

## Existing product images

- Product image files: [assets/products](./assets/products)
- Product index: [manifest.json](./manifest.json)
- Product images are synchronized from the public WooCommerce Store API by the scheduled/manual workflow in `.github/workflows/sync-products.yml`.

## Organize new media

Keep new files under `assets/` and use descriptive folders and filenames:

- `assets/branding/logos/`
- `assets/branding/banners/`
- `assets/marketing/reels/`
- `assets/marketing/campaigns/`
- `assets/general/<project-name>/`

The existing product sync currently stores product images in `assets/products/`. Do not move that folder unless the sync script and manifest are migrated together.

## Direct image URLs

For any file at `assets/example/photo.webp`, its direct public URL is:

`https://raw.githubusercontent.com/kasiancard/-vestashop-media/main/assets/example/photo.webp`

Use the direct URL in tools and websites that accept remote image URLs. GitHub's normal `blob` page is for viewing the file on GitHub; `raw.githubusercontent.com` serves the image bytes.

## Add an image by URL

1. Open **Actions**.
2. Select **Add image to media library**.
3. Choose **Run workflow**.
4. Enter a public HTTPS image URL.
5. Enter a destination path beginning with `assets/`, for example `assets/branding/banners/spring-campaign.webp`.
6. Run the workflow and check that it finishes successfully.

The workflow accepts image files up to 20 MB, requires an image response, and will not overwrite an existing path.

## Upload a file from your device

Open the repository on GitHub, navigate to the target folder (or create it by using a new filename with folders), choose **Add file → Upload files**, select the image, and commit. Keep individual files reasonably small; WebP/JPEG/PNG are suitable formats.

## Important

- This repository is public. Do not store private, personal, licensed-for-private-use, or confidential images here.
- Use images you own or have permission to publish and reuse.
- This is a lightweight media library, not a full CDN or private backup service.
- Product sync and manual media uploads are separate workflows.
