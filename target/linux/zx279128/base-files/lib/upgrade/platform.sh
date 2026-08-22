#!/bin/sh
# SPDX-License-Identifier: GPL-2.0-only

PART_NAME=firmware
REQUIRE_IMAGE_METADATA=1

platform_check_image() {
	local board="$(board_name)"

	case "$board" in
	zte,zxhne2631)
		return 0
		;;
	*)
		echo "Unsupported hardware. Sysupgrade failed"
		return 1
		;;
	esac
}

platform_do_upgrade() {
	local board="$(board_name)"

	case "$board" in
	zte,zxhne2631)
		default_do_upgrade "$1"
		;;
	*)
		default_do_upgrade "$1"
		;;
	esac
}
