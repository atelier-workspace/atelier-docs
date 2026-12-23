# ADR 0110: One atelier across devices, above its workspaces

- **Status**: accepted (2026-12-23)
- **Deciders**: Alexandre, Claude
- **Revises**: [ADR 0083](0083-sync-on-the-local-network.md) (keys,
  proof and joining), [ADR 0086](0086-joining-a-workspace-with-the-recovery-phrase.md)
  (what a phrase joins), [ADR 0087](0087-the-workspace-s-list-of-devices.md)
  (where the list of devices lives), [ADR 0109](0109-several-workspaces-on-a-device.md)
  (several workspaces) and [ADR 0105](0105-pairing-a-device-on-the-local-network.md)
  (what pairing gives).

## Context

Everything about sync belongs to a workspace today: its recovery phrase,
its list of devices, its pairing. With three workspaces there are three
phrases to keep, three pairings to make on each new device and three lists
to clean when a device is lost. Sync is something the person sets up for
their devices, not for each workspace.

What must be possible:

1. Start using Atelier on any kind of device.
2. Join an existing atelier from any device.
3. A device can leave the sync at any time.
4. A device can free the space a workspace takes, without deleting it.
5. A device can remove another from the sync at any time.
6. A device that already has workspaces can join an atelier: it gets the
   others, and the others get its own.
7. Later: merge workspaces, or make one from several documents.
8. One atelier has one key to remember, shared by its devices.

## Words

- **atelier** (a common noun, not the app's name): a person's workspaces
  and the devices that sync them. It is what syncs.
- **Keyring**: the small encrypted record of an atelier, held by each of
  its devices.

## Options

| Option | Why not |
|---|---|
| Keep everything per workspace | A phrase, a pairing and a list of devices for each |
| One phrase from which each workspace key is derived | One phrase, but the list of workspaces and of devices stays unshared: pairing is still one by one |
| **A keyring above the workspaces** | **Chosen** |

## Decision

### 1. The keyring

An encrypted, synced document of its own, kept in the app's data folder:

- the workspaces: id, key, name, and whether it was deleted;
- the devices: identity, name, whether it was removed, and which
  workspaces it holds.

It merges like any other document. No server holds it.

### 2. One key and one phrase

An atelier has one key, given by its 24-word phrase. **Each workspace keeps
a key of its own**, stored in the keyring and, wrapped by the atelier key,
next to the workspace and in its backups. So:

- the phrase opens everything, through the workspace keys it unlocks;
- existing pages are not encrypted again, and changing the phrase (§10)
  only wraps the keys again;
- a backup still opens with the phrase alone, even if every device is lost;
- a workspace can be shared on its own later.

### 3. Sync belongs to the device

A device has one identity, one switch and one connection to each other
device. Devices prove to each other that they hold the atelier key, sync
the keyring first, then each workspace both of them hold.

Pairing ([ADR 0105](0105-pairing-a-device-on-the-local-network.md)) keeps
its six digits, and gives the atelier key instead of a workspace key.

### 4. A new workspace goes everywhere

It shows on every device and **downloads by itself**, as soon as a device
that holds it is around. Without enough space, it stays listed with
"Download".

### 5. Offload and Download

"Offload" removes a workspace's content from this device only, and says so:
the workspace is not deleted, this frees space. It then shows "Download",
and is not downloaded again by itself.

"Offload" works only while another device that holds the workspace is
connected: the two sync one last time, then the content goes. The last copy
can't be offloaded.

### 6. Leaving and being removed

Both lead to the same state: the device keeps everything it holds, works on
its own, and can join again (§7).

Removing is not revoking: the device keeps what it has, and with the
phrase it can join again. A new phrase (§10) keeps it out.

A removal spreads from device to device: one that hasn't heard of it yet
may still sync with the removed one.

### 7. Joining with workspaces already there

The device takes the key of the atelier it joins and gives up its own.
Its workspaces are added to the keyring and go to the other devices. A
workspace both sides have (same id) is merged, never held twice.

If the device's former atelier had other devices, they stay on it until
they join too. The app says so before joining.

### 8. Deleting a workspace everywhere

A separate action from "Offload". The workspace is marked deleted in the
keyring and can be restored for 30 days, then each device drops it.

A device that comes back with changes to a workspace deleted meanwhile
keeps them as a new, separate workspace: nothing is lost in silence.

### 9. Existing workspaces

On the first launch with this, a new atelier phrase is drawn and shown, and
the workspaces of the device are added to the keyring with their keys.
Workspaces already synced between devices meet again by their id once those
devices join the same atelier.

The former phrase of each workspace still opens its older backups.

### 10. The phrase in Settings

The atelier's settings have an "Encryption" section:

- **Show the recovery phrase**, after the system asks for the person (Touch
  ID or the password);
- **Check a phrase**: type 24 words, and hear whether they are this
  atelier's;
- **New recovery phrase**: a new phrase and a new atelier key.

To show it again, the keyring keeps the phrase itself, not only the key it
gives. A device that holds the keyring can already open everything.

A new phrase wraps the workspace keys again; no page is encrypted again.
The other devices of the list receive the new key the next time they are
around: the old one is accepted for that only, from a device listed and not
removed. A removed device doesn't get it, so it can't sync or join again.
It still reads what it already holds, and the old phrase still opens older
backups: the screen says both.

## Consequences

- The saved format, the keys file, the sync's proof and pairing change.
  Devices must all be updated to sync.
- One phrase opens everything: losing or showing it concerns every
  workspace.
- A paired device can show the phrase, which ADR 0105 excluded.
- Asking for the person before showing the phrase needs a system service on
  each platform; a new dependency, if one is needed, is approved first.
- Sync still needs two devices on, on the same network. A new workspace
  may be listed well before it is downloaded.
- Without a server, the phrase alone brings no page back after the loss of
  every device: it takes a backup kept elsewhere too.
- Merging workspaces (point 7) is not designed here; document ids, unique
  across workspaces, leave it possible.

## Decided while building it (2026-12-23)

- **The keyring is a workspace without documents.** It is encrypted, saved,
  merged and synced by the code that already does so for workspaces.
- **Pages are never given for safe too early** (§5): a workspace leaves this
  device only once another one answered that it holds every change and every
  asset, and isn't offloading it too. Its backups here go with it.
- **Changes nobody else has** (§8): each workspace remembers whether it holds
  some, since no other device may be there to ask.
- **Who gets the new key** (§10). The keyring keeps each former key with the
  list of the devices the atelier had when it was replaced. A device that
  only has a former key gets the new one if it is on that list and wasn't
  removed. So a stranger who has the former phrase, and joins through a
  device that hasn't heard of the change, still gets nothing.
- **Two phrases changed apart** (§10), on devices that couldn't hear of each
  other: every device ends on the same one. Which one is arbitrary, since
  nothing says which came first.
- **Backups follow the new phrase** (§10): the keys file kept with this
  device's backups is wrapped again too. Only copies of backups made
  elsewhere before the change need the former phrase.
- **What a new phrase doesn't do**: the workspaces keep their keys. A device
  removed still opens the copies it has, not what comes after.
- **Not built yet**: "Download" by itself for lack of space (§4); showing or
  changing the phrase on Linux and Windows, which have no way yet to ask for
  the person: there, a phrase can only be checked.

## Confirmed by Alexandre (2026-12-23)

1. §5: no "Offload" without another device connected.
2. §8: deleting everywhere, with 30 days to restore.
3. §9: a new phrase for existing users, rather than keeping one
   workspace's.
4. §10: the phrase is kept, so that it can be shown again.
