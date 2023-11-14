all:
	@test -d etc/ploneintranet || git clone git@github.com:quaive/ploneintranet --depth 1 etc/ploneintranet
	cd etc/ploneintranet && git pull origin master
