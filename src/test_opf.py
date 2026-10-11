import pandapower as pp
import pandapower.networks as pn

net = pn.case14()          # IEEE 14-bus grid
pp.runopp(net)             # AC Optimal Power Flow solve karo

print(net.res_gen)         # har generator kitna bijli bana raha hai
print("Total cost:", net.res_cost)