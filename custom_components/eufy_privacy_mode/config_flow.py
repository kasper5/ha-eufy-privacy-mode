import ipaddress
import re
import voluptuous as vol
from homeassistant import config_entries
from homeassistant.helpers import selector
from .bridge import DOMAIN, Camera, Problem


class Flow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input=None):
        await self.async_set_unique_id(DOMAIN)
        self._abort_if_unique_id_configured()
        errors = {}
        if user_input:
            data = dict(user_input)
            code = (data.pop("code", "") or "").strip()
            for field in ("country", "serial"):
                data[field] = data[field].strip().upper()
            data["email"] = data["email"].strip()
            try:
                ip = ipaddress.IPv4Address(data["ip"].strip())
                if not ip.is_private or ip.is_loopback or ip.is_unspecified or ip.is_link_local:
                    raise ValueError
                data["ip"] = str(ip)
                if not re.fullmatch("T8417[A-Z0-9]{11}",data["serial"]) or not re.fullmatch("[A-Z]{2}",data["country"]):
                    raise ValueError
                await Camera(self.hass,data).perform("read", code or None)
            except ValueError:
                errors["base"]="invalid"
            except Problem as err:
                errors["base"]=str(err)
            else:
                return self.async_create_entry(title="Eufy Privacy Mode",data=data)
        form = vol.Schema({
            vol.Required("email"): str,
            vol.Required("password"): selector.TextSelector(selector.TextSelectorConfig(type=selector.TextSelectorType.PASSWORD)),
            vol.Required("country"): str,
            vol.Required("serial"): str,
            vol.Required("ip"): str,
            vol.Optional("code"):str,
        })
        return self.async_show_form(step_id="user",data_schema=form,errors=errors)
