const isGitHubPages = process.env.GITHUB_ACTIONS === "true";

/** @type {import('next').NextConfig} */
const nextConfig = {
  output: "export",
  images: {
    unoptimized: true
  },
  basePath: isGitHubPages ? "/llm-project-biof" : "",
  assetPrefix: isGitHubPages ? "/llm-project-biof/" : ""
};

export default nextConfig;
