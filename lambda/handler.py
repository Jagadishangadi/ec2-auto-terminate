import boto3
import datetime
import pytz
import os

def lambda_handler(event, context):
    sns = boto3.client("sns")
    ec2 = boto3.client("ec2")

    # Read SNS Topic ARN from environment variable
    topic_arn = os.environ["SNS_TOPIC_ARN"]

    regions = [r['RegionName'] for r in ec2.describe_regions()['Regions']]

    berlin_tz = pytz.timezone("Europe/Berlin")
    now_berlin = datetime.datetime.now(berlin_tz)

    # Only run at 4 PM Berlin time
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

    message = "Active EC2 instances detected:\n"
    for inst in running_instances:
        message += f"- {inst['InstanceId']} in {inst['Region']}\n"

    # Publish SNS alert
    sns.publish(
        TopicArn=topic_arn,
        Subject="EC2 Auto Shutdown Alert",
        Message=message
    )

    # Terminate instances
    for inst in running_instances:
        ec2_reg = boto3.client("ec2", region_name=inst["Region"])
        ec2_reg.terminate_instances(InstanceIds=[inst["InstanceId"]])

    return {
        "message": "SNS sent and EC2 instances terminated.",
        "terminated_instances": running_instances
    }