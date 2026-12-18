
import socket

try:
    import nmap
    USE_NMAP = True
except ImportError:
    USE_NMAP = False

def scan_with_socket(target, ports=[21, 22, 23, 25, 53, 80, 110, 143, 443, 3306, 8080]):
    open_ports = []
    for port in ports:
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                s.settimeout(1)
                result = s.connect_ex((target, port))
                if result == 0:
                    open_ports.append((port, "open"))
        except Exception as e:
            continue
    return open_ports

def scan_with_nmap(target):
    nm = nmap.PortScanner()
    nm.scan(hosts=target, arguments='-Pn -T4')
    results = []
    for host in nm.all_hosts():
        for proto in nm[host].all_protocols():
            lport = nm[host][proto].keys()
            for port in sorted(lport):
                state = nm[host][proto][port]['state']
                service = nm[host][proto][port].get('name', '')
                results.append((port, state, service))
    return results

def scan_target_ports(target):
    try:
        if USE_NMAP:
            return scan_with_nmap(target)
        else:
            return scan_with_socket(target)
    except Exception as e:
        return [("error", str(e))]
