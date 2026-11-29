//! Slotted on the RG280V has no Wi-Fi hardware, so that build is offline by construction:
//! every socket Slot could open (HTTP in `net`, the time servers in `sntp`, link play in
//! `link_net`) is refused before a name is looked up or a socket is made. All cart art comes
//! preloaded on the card (`Slot/Labels`); nothing is scraped or fetched on the device.

/// True on a build with no network at all (the RG280V).
pub const OFFLINE: bool = cfg!(feature = "rg280v");

/// Why a network call was refused on an offline build.
pub const REASON: &str = "no network on this device (offline build)";

/// `REASON` as an I/O error, for the socket layers that return one.
pub fn io_error() -> std::io::Error {
    std::io::Error::new(std::io::ErrorKind::Unsupported, REASON)
}

#[cfg(test)]
mod tests {
    #[test]
    fn only_the_rg280v_is_offline() {
        assert_eq!(super::OFFLINE, cfg!(feature = "rg280v"));
    }
}
