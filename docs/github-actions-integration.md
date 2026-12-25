# GitHub Actions Integration Guide

The [PR review workflow example](../examples/github-actions/pr-review-workflow.yml)
runs the [PR review assistant](../recipes/pr-review-assistant/) on branches within
your repository. It fetches the pull request diff, sends it to the configured model
provider, and posts the generated Markdown as a pull request comment. Enable it
only for repositories whose diffs you can share with that provider.

## Setup

1. Add your provider key as the `LLM_API_KEY` Actions repository secret. The default
   model provider is NVIDIA NIM.
2. Copy the example into the workflow directory:

   ```bash
   mkdir -p .github/workflows
   cp examples/github-actions/pr-review-workflow.yml .github/workflows/pr-review.yml
   ```

3. Open a pull request from a branch in the same repository to try it.

The job checks out the pull request’s base revision to run the recipe and
uses the GitHub API to fetch the diff. It requests `contents: read` and
`pull-requests: write` so it can check out the base revision and post a comment.
It skips fork and Dependabot pull requests, where GitHub normally withholds
repository secrets or restricts the token. See
[GitHub’s pull request workflow documentation](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#pull_request).
