tag: user.unix_utilities
-

core {user.unix_utility}+ [over]:
    utilities = string.join(" ", unix_utility_list)
    insert(utilities + " ")
