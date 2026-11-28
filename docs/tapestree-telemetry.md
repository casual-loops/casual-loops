 # Tapestree telemetry

The public profile publishes only the age of the latest default-branch commit, commits reachable from the default branch in the preceding 30 days, and the count of open issues (excluding pull requests). No private titles, messages, source code, identifiers or credentials are written to the badge.

## Setup

1. Create a fine-grained personal access token with resource owner `tapestreehq`, selected repository `tapestree`, and read-only Contents and Issues permissions (Metadata read is automatic). Choose an expiration and obtain organization approval if required.
2. In `casual-loops/casual-loops`, add an Actions repository secret named `TAPESTREE_READ_TOKEN`. Never commit the token.
3. Merge the workflow into `main`, then run **Refresh Tapestree telemetry** from the Actions tab on `main`.
4. Confirm the job succeeds and the SVG updates on the profile. The workflow runs daily at 12:17 UTC and can also be dispatched manually. On API failure it retains the previous badge; check Actions for failures and renew the token before expiry.

The profile repository's workflow token requires Contents write to commit the generated SVG. If branch rules prevent direct pushes, adapt the publishing step to the applicable review policy. Review the decision to make these aggregate private repository metrics public before merging.
