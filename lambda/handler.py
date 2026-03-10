import boto3
import datetime
import pytz

SNS_TOPIC_ARN = "REPLACE_ME"

def lambda_handler(event, context):
    sns = boto3.client("sns")
    ec2 = boto3.client("ec2")

    regions = [r['RegionName'] for r in ec2.describe_regions()['Regions']]

    berlin_tz = pytz.timezone("Europe/Berlin")
    now_berlin = datetime.datetime.now(berlin_tz)

    if now_berlin.hour != 16:
        return {"message": "Not 4 PM Berlin time. Exiting."}

    running_instances = []

    for region in regions:
        ec2_reg = boto3.client("ec2", region_name=region)

        response = ec2_reg.describe_instances(
            Filters=[{"Name": "instance-state-name", "Values": ["running"]}]
        )

        for reservation in response["Reservations"]:
            for instance in reservation["Instances"]:
                running_instances.append({
                    "InstanceId": instance["InstanceId"],
                    "Region": region
                })

    if not running_instances:
        return {"message": "No running EC2 instances found."}

    message = "Active EC2 instances detected at 4 PM Berlin time:\n"
    for inst in running_instances:
        message += f"- {inst['InstanceId']} in {inst['Region']}\n"

    sns.publish(
        TopicArn=SNS_TOPIC_ARN,
        Subject="EC2 Auto Shutdown Alert",
        Message=message
    )

    for inst in running_instances:
        ec2_reg = boto3.client("ec2", region_name=inst["Region"])
        ec2_reg.terminate_instances(InstanceIds=[inst["InstanceId"]])

    return {
        "message": "SNS sent and EC2 instances terminated.",
        "terminated_instances": running_instances
    }