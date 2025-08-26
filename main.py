import os
import re

def convert_ipv4_to_ipv6(ipv4):
    return f"::ffff:{ipv4}"

def convert_prefix_to_ipv6(ipv4_prefix):
    # This is a simplification. Real-world conversion might require more complex logic.
    return 64

def main():
    configs_dir = "configs"
    completed_dir = "completed"

    if not os.path.exists(completed_dir):
        os.makedirs(completed_dir)

    for filename in os.listdir(configs_dir):
        input_path = os.path.join(configs_dir, filename)
        output_path = os.path.join(completed_dir, filename)

        if os.path.isfile(input_path):
            with open(input_path, "r") as f:
                lines = f.readlines()

            new_lines = []
            for line in lines:
                stripped_line = line.strip()
                # Handle 'ip address' lines
                if stripped_line.startswith("ip address"):
                    match = re.search(r"ip address (\S+) (\S+)", stripped_line)
                    if match:
                        ipv4 = match.group(1)
                        ipv6 = convert_ipv4_to_ipv6(ipv4)
                        new_lines.append(f" ipv6 address {ipv6}/128\n")
                    else:
                        new_lines.append(line)
                # Handle 'ip route' lines
                elif stripped_line.startswith("ip route"):
                    match = re.search(r"ip route (\S+) (\S+) (\S+)", stripped_line)
                    if match:
                        dest = match.group(1)
                        mask = match.group(2)
                        next_hop = match.group(3)
                        if dest == "0.0.0.0" and mask == "0.0.0.0":
                            ipv6_next_hop = convert_ipv4_to_ipv6(next_hop)
                            new_lines.append(f"ipv6 route ::/0 {ipv6_next_hop}\n")
                        else:
                            ipv6_dest = convert_ipv4_to_ipv6(dest)
                            ipv6_next_hop = convert_ipv4_to_ipv6(next_hop)
                            prefix_len = convert_prefix_to_ipv6(mask)
                            new_lines.append(f"ipv6 route {ipv6_dest}/{prefix_len} {ipv6_next_hop}\n")
                    else:
                        new_lines.append(line)
                # Handle 'access-list' lines
                elif stripped_line.startswith("access-list"):
                    match = re.search(r"access-list (\d+) (permit|deny) (\S+) (\S+)", stripped_line)
                    if match:
                        acl_num = match.group(1)
                        action = match.group(2)
                        src_ip = match.group(3)
                        wildcard = match.group(4)
                        ipv6_src = convert_ipv4_to_ipv6(src_ip)
                        # This is a simplification for wildcard mask
                        prefix = "/128" if wildcard == "0.0.0.0" else "/64"
                        new_lines.append(f"ipv6 access-list {acl_num} {action} {ipv6_src}{prefix} any\n")
                    else:
                        new_lines.append(line)
                else:
                    new_lines.append(line)

            with open(output_path, "w") as f:
                f.writelines(new_lines)

            print(f"Converted {filename} and saved to {output_path}")

if __name__ == "__main__":
    main()