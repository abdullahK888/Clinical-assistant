#!/bin/bash
 
#---------------------------------------------------------------------------------
#Self-Healing-System
#Bash - Script
#Author :-  Abdullah Imteyaz Khan
#Discription:- Monitors the system, Detects  any Issue or Anomaly and  Fixes them.
#Usage:-  sudo bash  self-healing-script.sh
#----------------------------------------------------------------------------------

#----------------------------------------------------------------------------------
#Configurations i.e. variables : match them to your environment.
#----------------------------------------------------------------------------------
CPU_THRESHOLD=85
DISK_THRESHOLD=90
DISK_PATH="/"
SERVICE=nginx
LOG_FILE="/var/log/self-healing-script.log"


#---------------------------------------------------------------------------------
#color coding  :  0/1 : bold or normal ;  rest are codes for the colors.
#---------------------------------------------------------------------------------
RED='\033[0;31m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
GREEN='\033[0;32m'
NC='\033[0m'

#----------------------------------------------------------------------------------
#FUNCTION      :  LOG [log]
#PURPOSE       :  TO GIVE TIMESTAPS TO TEH LOG ON TEH C;I AND TEH LOG FILES.
#USAGE         :  LOG : YOUR MESSAGE.
#----------------------------------------------------------------------------------
log()  {
	local MESSAGE="$1"
	local TIMESTAMP
	TIMESTAMP=$(date '+%Y-%m-%d %H:%M:%S')
	echo -e "${CYAN}[${TIMESTAMP}]${NC}  ${MESSAGE}"
	echo -e "[${TIMESTAMP}]  ${MESSAGE}" >> $LOG_FILE
}

	#TIMESTAMP APPENDED TO THE FILE


#------------------------------------------------------------------------------------
#FUNCTION   :  CHECK THE CPU [check_cpu]
#PURPOSE    : FIND ANY PROCESS THAT CONSUMING  CPU MORE THAN THE THRESHOLD , AND KILL IT.
#HOW        : ps aux lists all processes with their CPU usage
#          	 We sort by CPU (column 3), take the top one, and check its value 
#------------------------------------------------------------------------------------

check_cpu() {
	log "CHECKING CPU USAGE NOW ..."
	TOP_PROCESS=$(ps aux --sort=-%cpu  |  awk 'NR==2')
	CPU_USAGE=$(echo "$TOP_PROCESS" | awk '{print $3}' | cut -d'.' -f1)

	PROCESS_NAME=$(echo "$TOP_PROCESS" | awk '{print$11}')   	#prints out the  11th coloumn.
	PROCESS_PID=$(echo "$TOP_PROCESS"  | awk '{print$2}')		#prints out the second colouomn, itst teh pid sdction.

if [ "$CPU_USAGE" -gt "$CPU_THRESHOLD" ];  then
	log "${RED} HIGH ALERT ON THE CPU: ${PROCESS_NAME} (PID :{$PROCESS_PID}) is using ${CPU_USAGE}%${NC}"
	log "Killing process with exceeding limits, PID: ${PROCESS_PID} ..."
	kill -15 "$PROCESS_PID"

	sleep 2         #gives the system a moment to terminate the said process
	
	if ps -p "$PROCESS_PID" > /dev/null 2>&1; then
            log "${RED}Process still running. Force killing...${NC}"
            kill -9 "$PROCESS_PID"
        else
            log "${GREEN}✔ Process ${PROCESS_PID} terminated successfully.${NC}"
        fi
    else
        log "${GREEN}✔ CPU usage is normal (top process: ${PROCESS_NAME} at ${CPU_USAGE}%)${NC}"
    fi

}


#-----------------------------------------------------------------------------------------------------------------------------------
#FUNCTION   :  CHECK THE DISK USAGE [check_disk]
#PURPOSE    : FIND ANY PROCESS THAT CONSUMING DISK SPACE  MORE THAN THE THRESHOLD , AND THEN CLEAN THE TEMP/LOGS FILES.
#HOW        :  df -h shows the values then we extract the usage percentage.
#------------------------------------------------------------------------------------------------------------------------------------

check_disk() {

	log "CHECKING DISK USAGE ON ${DISK_PATH} ..."

	DISK_USAGE=$(df -h "$DISK_PATH" | awk 'NR==2{print $5}' | tr -d '%' )

  if [ "$DISK_USAGE" -gt "$DISK_THRESHOLD" ]; then
        log "${RED}  DISK USAGE HIGH: ${DISK_USAGE}% used on ${DISK_PATH}${NC}"
        log "Cleaning up temporary and log files..."
 
        find /tmp -type f -mtime +7 -delete 2>/dev/null
        log "  → Cleaned old files from /tmp"
 
        find /var/log -type f -name "*.log" -size +50M -exec truncate -s 0 {} \;
        log "  → Truncated log files larger than 50MB in /var/log"
 
        NEW_USAGE=$(df -h "$DISK_PATH" | awk 'NR==2 {print $5}')
        log "${GREEN}✔ Cleanup done. Disk usage now: ${NEW_USAGE}${NC}"
    else
        log "${GREEN}✔ Disk usage is normal: ${DISK_USAGE}% used.${NC}"
    fi


}


#-------------------------------------------------------------------------------------------------------
#FUNCTION   :  CHECK THE SERVICE STATUS [check_service]
#PURPOSE    : CHECK WHETEHER ALL TEH SAID SERVICES ARE ACTIVE AND RUNNING, IF NOT RESTART THEM UNDER THE  VAR SERVICES.
#HOW        : WE USE THE SYSTEMCTL COMMAND TO CHECK AND THEN RUN SYSTEMCTL RESTART.
#--------------------------------------------------------------------------------------------------------

check_service() {
	log "CHECKING SERVICE '${SERVICE}' STATUS..."
	STATUS=$(systemctl is-active "$SERVICE"  2>/dev/null)  #The 2 here hides the error message 

	 if [ "$STATUS" != "active" ]; then
	   log "${RED} ALERT ${SERVICE} IS ${STATUS}. ATTEMPTING TO RESTART...${NC}"  

	 systemctl restart "$SERVICE" 2>/dev/null
        sleep 3  # Wait for service to come back up
 
        # Check again after restart attempt
        NEW_STATUS=$(systemctl is-active "$SERVICE" 2>/dev/null)
 
        if [ "$NEW_STATUS" = "active" ]; then
            log "${GREEN}✔ Service '${SERVICE}' restarted successfully.${NC}"
        else
            log "${RED}✗ Failed to restart '${SERVICE}'. Manual intervention needed.${NC}"
        fi
    else
        log "${GREEN}✔ Service '${SERVICE}' is running normally.${NC}"
    fi

}


#----------------------------------------------------------------------------------------------------------
#FUNCTION  : SHOW SUMMARY [show_summary]
#PURPOSE   : PRINT A QUICK OVERVIEW AT THE START
#----------------------------------------------------------------------------------------------------------

show_summary() {
    echo -e "\n${CYAN}============================================${NC}"
    echo -e "${CYAN}     Self-Healing System Assistant         ${NC}"
    echo -e "${CYAN}============================================${NC}"
    echo -e "  Hostname   : $(hostname)"
    echo -e "  Date/Time  : $(date)"
    echo -e "  Uptime     : $(uptime -p)"
    echo -e "  Log File   : ${LOG_FILE}"
    echo -e "${CYAN}============================================${NC}\n"
}

 

# -----------------------------------------------------------------------------
# MAIN — entry point of the script
# This is where execution begins. Functions are called in order.
# -----------------------------------------------------------------------------

main() {

    # Create log file if it doesn't exist
    touch "$LOG_FILE" 2>/dev/null || {
      
	echo "Cannot write to $LOG_FILE. Try running with sudo."
        exit 1
    }
 
    show_summary
    log "===== Starting System Health Check ====="
 
    check_cpu       # Step 1: CPU check
    check_disk      # Step 2: Disk check
    check_service   # Step 3: Service check
 
    log "===== Health Check Complete ====="
    echo -e "\n${GREEN}Done. Full log saved to: ${LOG_FILE}${NC}\n"
}
 
# Run main — the "$@" passes any command-line arguments through
main "$@"

