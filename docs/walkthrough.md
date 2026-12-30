# A change from idea to merge

One change, from a chat message to a finished spec, through all the parts. The example is a small web shop: a shopper should get an email when the parcel ships. It assumes the [whole set](adoption.md#the-whole-set-on-kubernetes) is installed. Which questions an agent asks and in which order it works depend on its instructions and skills; the projects give it the places to do so.

```mermaid
sequenceDiagram
  participant P as Person
  participant R as Room and connector
  participant O as Session operator
  participant A as Agent session
  participant T as Services over MCP
  P->>R: message
  R->>O: message for the room's pool
  O->>A: start a session
  A->>T: search any-rag, write the spec in any-sdd
  A->>R: questions are waiting
  P->>T: answers and approves
  P->>R: go on
  A->>T: tasks, secrets, retro
  A->>R: done
```

## 1. The message

In the room, Alice writes: "Send shoppers an email when their parcel ships."

The [Matrix connector](projects/matrix-connector.md) checks that she may be heard and passes the text to the `SessionPool` of the room, marked as an owner's if she is listed as one. The connector speaks Matrix; other messengers come in through a Matrix bridge.

## 2. A session starts

The [session operator](projects/session-operator.md) starts a session: one object and one pod, with Claude Code in the agent container and a proxy sidecar beside it. There is one session per room while it lives.

The agent reaches its tools through the MCP gateway, which holds the logins. It answers with a tool of the connector; its normal reply reaches nobody.

## 3. What is already known

The agent searches [any-rag](projects/any-rag.md) for notes and earlier specs about shipping and email. Each hit cites the document it came from.

![any-rag web UI: a search in the documents of a demo shop, each hit with its file, heading and related documents](https://raw.githubusercontent.com/damnedmaker/any-rag/4e5ff12d2474044f2227ed07d1036701fccf7755/docs/images/search.png)

## 4. The spec and its questions

The agent creates a spec in [any-sdd](projects/any-sdd.md) and writes the plan as cards. Each choice it should not make alone becomes a question with options and a recommendation. A follow-up stays locked until its option is picked. It moves the spec to review and tells the room.

## 5. A person answers and approves

Alice opens the spec in the web UI, answers the questions and approves. Approval is refused while a question is open. Who else can answer or approve, agents included, depends on [your setup](security.md#person-to-agent).

![any-sdd review page of the spec order-emails: one answered question, one open follow-up and a locked one below it](https://raw.githubusercontent.com/damnedmaker/any-sdd/d15ea6bc798fa26d629bf8865955c587a3fd7757/docs/images/web-review.png)

Alice then writes "approved" in the room. If the earlier session has ended, a new one starts; it knows only what is in the room, and reads the plan and the answers from any-sdd.

## 6. The work

The agent writes an implementation plan and cuts it into tasks. Task status moves one step at a time, and a blocker stays visible. The picture shows another example spec, `checkout-flow`.

![any-sdd task page from the demo data: a task in progress, blocked by another task that is still to do](https://raw.githubusercontent.com/damnedmaker/any-sdd/d15ea6bc798fa26d629bf8865955c587a3fd7757/docs/images/web-task.png)

The email service needs a password in the deployment repository. The agent asks [any-secrets](projects/any-secrets.md) to generate one and to put it into the encrypted file. It gets the file back with the value inside, encrypted, and never sees the value. The file itself is meant to travel by a one-time upload link, so the agent needs an egress rule for the any-secrets host; such a rule [opens the direct path](security.md#mcp-gateway) past the gateway. The agent does choose where the value goes, so this is [not a defence against a hostile agent](security.md#services).

The agent reaches the git host through an egress rule: the sidecar adds the token to the requests the rule allows. The token stays out of the agent container, but the agent can use it within what the rule and the token permit.

## 7. Merge and finish

Review, CI and merge stay with your git host and your rules; none of these projects merges anything. When the change is merged, the agent marks the tasks done, writes the retro and sets the spec to done. any-sdd pushes the spec to any-rag, so the next search finds what was decided and why.

## What this walk did not show

- A session ends when it is idle or closed; what it did stays in the operator's history, by default for 72 hours after the run ends, and reading it [needs an admin token or a token of its pool](security.md#person-to-agent).
- Every part has limits: see the [security model](security.md) and each project's page.

Next: [security model](security.md).
