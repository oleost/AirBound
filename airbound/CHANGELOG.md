# Changelog

## 0.15.19

- Caddy, which serves your address, is built without an old library that had known security flaws and no fix (AirBound didn't use the part they are in), and gets the newest CrowdSec module (0.15.2). There is nothing you have to do.

## 0.15.18

- The add-on gets the newest security fixes for the Alpine Linux packages it is built on (SQLite and BusyBox), and Caddy is built with the newest version of its cryptography library. There is nothing you have to do.

## 0.15.17

- The programs AirBound bundles are updated: CrowdSec 1.8.3, frp 0.72.1 (built with Go 1.27.5), and Caddy built with Go 1.27.5 and the newest versions of its libraries. They fix known security flaws in these programs. The add-on also moves to the newest Alpine Linux (3.25). There is nothing you have to do.

## 0.15.16

- AirBound's "Needs attention" notification no longer tells you to open AirBound for problems you fix somewhere else, such as updating Home Assistant, a login setting in configuration.yaml, or a payment on Patreon. Each problem still says where to fix it. There is nothing you have to do.

## 0.15.15

- **AirBound warns when your Home Assistant version has a known security flaw.** Home Assistant publishes warnings about its own versions, such as the one about version 2026.12.1 and older this week. While remote access is on and the version you run is affected, the AirBound status page and a Home Assistant notification say so, with a link to the warning and the version to update to. Remote access stays on; turning it off until you have updated is your choice.
- To know about these warnings, AirBound reads Home Assistant's public list at alerts.home-assistant.io about once an hour, the same list Home Assistant reads for its own Repairs.
- **If you run Home Assistant 2026.12.1 or older, update to 2026.12.2 now** (Settings → System → Updates; make a backup first).

## 0.15.14

- The add-on uses the newest version (51) of its cryptography library, built with OpenSSL 4.1.1. There is nothing you have to do.

## 0.15.13

- Caddy, which serves your address, is built with the newest OpenTelemetry libraries, which fix a way to slow it down with crafted requests. There is nothing you have to do.

## 0.15.12

- Caddy, which serves your address, gets the newest CrowdSec module (0.15.1), which recognises blocked addresses more reliably and has an updated attack rule, and is built from the newest Caddy build image. There is nothing you have to do.

## 0.15.11

- Caddy, which serves your address, is built from the newest Caddy build image, with its latest fixes. There is nothing you have to do.

## 0.15.10

- **If you run your own relay server on Debian:** its automatic updates now also install Debian's stable updates, such as time zone fixes, without waiting for the next Debian point release. Run the command from the **Relay server** step on the server again whenever you like to get this; nothing breaks if you don't.
- With the hosted relay, or through your router, there is nothing you have to do.

## 0.15.9

- AirBound is no longer marked as an early, experimental release. Nothing changes in how it works, and there is nothing you have to do.

## 0.15.8

- Security updates to frp and Caddy, which carry and serve your address. Both are now built with the newest Go, which fixes a fault that could let someone on the internet stop them.
- CrowdSec can again write the temporary files its database sometimes needs. The stricter limits from 0.15.6 blocked the folder it used.
- **If you run your own relay server:** open the **Relay server** step in AirBound and run its command on the server again to get the new frp there too. Your connection keeps working while you wait.
- With the hosted relay, or through your router, there is nothing you have to do.

## 0.15.7

- CrowdSec now finds its files for looking up where an address is from. They were stored in the wrong folder, so that lookup never worked; blocking itself was not affected.

## 0.15.6

More from the security review. Nothing here was known to be misused, and there is nothing you have to do.

- **Each program inside AirBound is now limited to its own files.** The parts that face the internet (the proxy, the relay connection and CrowdSec) could until now read everything in the add-on, including AirBound's settings and the copy of your Home Assistant configuration folder it uses to see who has two-step login. With the new AppArmor profile, a hole in one of them no longer gives that away. Home Assistant shows this as a higher security rating for the add-on.
- **The two-step check holds even if Home Assistant changes its login.** Any answer from Home Assistant that would log someone in is stopped without two-step login, whatever Home Assistant calls it in a later version.
- With a relay, a connection that claims to come from your home network is refused in one more case (a private IPv6 range Home Assistant counts as local).
- The AirBound panel now tells the browser to run only its own scripts, as an extra guard for the page where you manage remote access.

## 0.15.5

A security review of AirBound. Nothing here was known to be misused, and there is nothing you have to do.

- **The hosted relay's website can't change how AirBound is set up.** The address and key it hands out are now checked before AirBound uses them, so even if airbound.dev were taken over, it could only give your Home Assistant a plain address under airbound.dev.
- **Linking to the hosted relay is harder to trick.** The login with Patreon or GitHub only starts from the page that shows your code, in the browser that opened it. If your support already covers all its Home Assistants, the link page asks which one the new one replaces; none is unlinked by itself any more.
- The programs that face the internet (the proxy, the relay connection and CrowdSec) no longer get AirBound's own key to Home Assistant.
- With a relay, a connection that claims to come from your home network is refused in a few more cases.

## 0.15.4

- Updated frp, which carries AirBound's connection, to 0.72.0. It fixes a fault where a closed connection could keep a processor core busy, and reconnects faster after a dropped connection.
- Security updates to Caddy, which serves your address.
- **If you run your own relay server:** open the **Relay server** step in AirBound and run its command on the server again to get the new frp there too. Your connection keeps working while you wait.
- With the hosted relay, or through your router, there is nothing you have to do.

## 0.15.3

- Security updates to the parts AirBound is built on: frp, Caddy with its CrowdSec bouncer, CrowdSec and the Python base image.
- **If you run your own relay server, please update it:** open the **Relay server** step in AirBound and run its command on the server again, then restart the server. A fault in the firewall AirBound set up could stop the server's automatic security updates after a restart. This fixes that and installs the updated frp. Your connection keeps working as before.
- With the hosted relay, or through your router, there is nothing you have to do.

## 0.15.1

- This changelog: Home Assistant now shows what is new when AirBound has an update.

## 0.15.0

- **Only apps you approve can log in from outside.** A link to your real login page could name another site as the app you are logging in to, and that site would get your login, two-step code included. AirBound now stops such logins and says why on the login page.
- Your browser and the official Home Assistant apps always work, and devices already logged in stay logged in.
- **If you use your own Alexa or Google Assistant link, or another app that logs in from outside:** the next time it has to log in, allow it under **Allowed apps** on AirBound's overview page. You can also turn the check off there.

## 0.14.6

- GitHub Sponsors is a second way to get access to the hosted relay, besides Patreon.

## 0.14.5

- The airbound.dev website has a tab icon, also on Safari and iPhone home screens.

## 0.14.4

- Documentation brought in line with what AirBound does today.

## 0.14.3

- After a restore from another machine, the notification says how to open AirBound's page.

## 0.14.2

- The key that identifies this machine is never stored in a file a backup holds.
- Linking to airbound.dev again while remote access is on keeps working.

## 0.14.1

- Trying to go live while waiting for your confirmation after a restore now shows a clear message.

## 0.14.0

- **A restored backup can't go live or take over an address by itself.** After a restore, remote access stays off until you confirm in the panel.

Earlier versions are in the [project's history](https://github.com/oleost/AirBound/commits/main).
