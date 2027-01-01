export const appName = "Project Template Docs";
export const docsRoute = "/";

export const gitConfig = {
    user: "Nlkomaru",
    repo: "project-template",
};

export const githubUrl = `https://github.com/${gitConfig.user}/${gitConfig.repo}`;

const publicBase = import.meta.env.BASE_URL.replace(/\/+$/, "");

export const docsIndexUrl = `${publicBase}/api/docs.json`;
export const searchIndexUrl = `${publicBase}/api/search.json`;
