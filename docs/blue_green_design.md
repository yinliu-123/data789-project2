# Blue-Green Deployment Design (fill this in)

> Deliverable for Part B. Explain the strategy and show it working with the
> provided `docker-compose.blue-green.yml` + `switch_traffic.sh`. No Kubernetes.

## 1. Strategy
- Blue and green run side by side with blue runs on port 8001 and green
 runs on port 8002 with Nginx in fron on port 8080.Before switch, blue
 serves as the active. After switch, green serves as the active. 
- Nginx only sends the traffic to the active API. 

## 2. Cutover
- The script of `swithc_traffic.sh` checks the standby API's `/health` 
endpoint, changes the active backend in nginx.conf, and reloads the 
Nginx. 
- During switch, new requests go to the new API(green) while the old 
API(blue) finish requests already in progress.  


## 3. Health gate & rollback
- Before switching, the script of `swithc_traffic.sh` checks the standby
API's `/health` endpoint. The script proceeds only after the health check succeeds. 
The script exits and Nginx continue send traffic to blue if attempt 
to obtain `/health` endpoint fail.
- To rollback, run the `bash deployment/switch_traffic.sh` again. With green active, the script checks the '/health` endpoint on green
before updating the traffic route.


## 4. How this maps to Kubernetes (1 short paragraph)
- Nginx became a Serive and blue-green became two different Deployment.
Change the Service's selector would switch traffic.  

## 5. Evidence
- Initial blue green deployment build 
![Terminal output showing blue green build](../evidence/Blue_green_build.png)
- Blue green switch
![Terminal output showing blue green switch](../evidence/Blue_green_switch.png)
- Tail 20 of blue green switch log
![Terminal output showing blue green switch log tail 20](../evidence/Blue_green_switch_log.png)
- Rollback
![Terminal output showing rollback swtich](../evidence/Blue_green_rollback_switch.png)
- Write http_code in blue-green-rollback-status.log during rollback. Use uniq -c to count http-code in log. 
There is only 200(sucess) no 000(fail).
![Terminal output showing HTTP code summary in rollback log](../evidence/Blue_green_rollback_status_log_summary.png)

